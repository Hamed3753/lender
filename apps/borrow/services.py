from collections import defaultdict
from datetime import date

from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Prefetch
from django.utils import timezone

from .errors import BorrowingError, ReceivingError
from .models import BorrowedEquipment, EquipmentInstance


@transaction.atomic
def user_reserves_equipment(user: User, equipment_id: int | str) -> int:
    """
    Reserve an equipment instance for a user.
    
    Args:
        user: The user requesting the reservation
        equipment_id: ID of the equipment to reserve
        
    Returns:
        int: ID of the created BorrowedEquipment record
        
    Raises:
        BorrowingError: If user has reached limit, equipment not found, or no available instances
    """
    active_count = BorrowedEquipment.objects.filter(
        borrowed_by=user,
        is_active=True,
    ).count()

    if active_count >= 3:
        raise BorrowingError("borrowLimitReached")

    available_instance = EquipmentInstance.objects.select_for_update().filter(
        equipment_id=equipment_id,
        status=EquipmentInstance.Status.AVAILABLE,
    ).select_related("equipment").first()

    if not available_instance:
        if not EquipmentInstance.objects.filter(equipment_id=equipment_id).exists():
            raise BorrowingError("equipmentNotFound")
        raise BorrowingError("noAvailableInstance")

    borrowed_equipment = BorrowedEquipment.objects.create(
        equipment_instance=available_instance,
        borrowed_by=user,
    )

    available_instance.status = EquipmentInstance.Status.RESERVED
    available_instance.save(update_fields=["status"])

    return borrowed_equipment.id


@transaction.atomic
def receive_borrowed_equipment(borrowed_equipment_id: int) -> BorrowedEquipment:
    """
    Mark borrowed equipment as received.
    
    Args:
        borrowed_equipment_id: ID of the borrowed equipment
        
    Returns:
        BorrowedEquipment: The updated borrowed equipment instance
        
    Raises:
        ReceivingError: If equipment is not found, inactive, or already received
    """
    try:
        borrowed_equipment = BorrowedEquipment.objects.select_related(
            "equipment_instance"
        ).get(pk=borrowed_equipment_id)
    except BorrowedEquipment.DoesNotExist:
        raise ReceivingError("notFound")

    if not borrowed_equipment.is_active:
        raise ReceivingError("inactiveEquipment")

    if borrowed_equipment.received_at is not None:
        raise ReceivingError("alreadyReceived")

    borrowed_equipment.received_at = timezone.now()
    borrowed_equipment.save(update_fields=["received_at"])

    borrowed_equipment.equipment_instance.status = EquipmentInstance.Status.BORROWED
    borrowed_equipment.equipment_instance.save(update_fields=["status"])

    return borrowed_equipment


def notify_overdue_equipment_owners() -> dict:
    """
    Notify equipment owners about users with overdue equipment returns.
    
    Returns:
        dict: Summary with keys:
            - total_overdue_items: Total number of overdue items
            - users_count: Number of users with overdue items
            - notifications_sent: Number of notifications sent
            - notifications_by_user: Dict mapping username to list of notification details
    """
    from apps.equipment.models import EquipmentNotification

    today = date.today()

    overdue_items = (
        BorrowedEquipment.objects.filter(
            is_active=True,
            returned_at__isnull=True,
            due_date__lt=today,
        )
        .select_related(
            "borrowed_by",
            "equipment_instance",
            "equipment_instance__equipment",
        )
        .prefetch_related(
            Prefetch(
                "equipment_instance__equipment__notifications",
                queryset=EquipmentNotification.objects.all(),
            )
        )
    )

    user_overdue_map = defaultdict(list)
    for item in overdue_items:
        user_overdue_map[item.borrowed_by].append(item)

    total_notifications_sent = 0
    notifications_by_user = {}

    for user, overdue_list in user_overdue_map.items():
        overdue_count = len(overdue_list)
        user_notifications = []

        # Group by equipment to avoid sending duplicate notifications per equipment
        equipment_notifications_map = {}
        for borrowed_item in overdue_list:
            equipment = borrowed_item.equipment_instance.equipment
            if equipment.id not in equipment_notifications_map:
                equipment_notifications_map[equipment.id] = {
                    "equipment": equipment,
                    "notifications": list(equipment.notifications.all()),
                }

        for equipment_id, data in equipment_notifications_map.items():
            equipment = data["equipment"]
            notifications = data["notifications"]

            message = (
                f"User {user.username} ({user.get_full_name() or user.email}) "
                f"has {overdue_count} overdue equipment item(s). "
                f"Equipment: {equipment.name}"
            )

            for notification in notifications:
                notification.send(message)
                total_notifications_sent += 1
                user_notifications.append({
                    "equipment": equipment.name,
                    "channel": notification.channel,
                    "recipient": notification.recipient,
                    "message": message,
                })

        notifications_by_user[user.username] = user_notifications

    return {
        "total_overdue_items": len(overdue_items),
        "users_count": len(user_overdue_map),
        "notifications_sent": total_notifications_sent,
        "notifications_by_user": notifications_by_user,
    }
