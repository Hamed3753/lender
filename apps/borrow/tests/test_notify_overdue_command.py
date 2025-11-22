from datetime import date, timedelta
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from apps.borrow.models import BorrowedEquipment, EquipmentInstance
from apps.borrow.services import notify_overdue_equipment_owners
from apps.equipment.models import Equipment, EquipmentNotification


class NotifyOverdueEquipmentCommandTest(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            username="user1",
            email="user1@example.com",
            first_name="John",
            last_name="Doe",
        )
        self.user2 = User.objects.create_user(
            username="user2",
            email="user2@example.com",
        )

        self.equipment1 = Equipment.objects.create(
            name="Laptop",
            manufacturers="Dell",
            supplier="TechSupply",
        )
        self.equipment2 = Equipment.objects.create(
            name="Camera",
            manufacturers="Canon",
            supplier="PhotoSupply",
        )

        self.instance1 = EquipmentInstance.objects.create(
            equipment=self.equipment1,
            asset_code="LAPTOP001",
        )
        self.instance2 = EquipmentInstance.objects.create(
            equipment=self.equipment2,
            asset_code="CAMERA001",
        )
        self.instance3 = EquipmentInstance.objects.create(
            equipment=self.equipment1,
            asset_code="LAPTOP002",
        )

        self.notification1 = EquipmentNotification.objects.create(
            equipment=self.equipment1,
            channel=EquipmentNotification.Channels.EMAIL,
            recipient="owner1@example.com",
        )
        self.notification2 = EquipmentNotification.objects.create(
            equipment=self.equipment2,
            channel=EquipmentNotification.Channels.SMS,
            recipient="+1234567890",
        )

    def test_notifies_overdue_equipment(self):
        BorrowedEquipment.objects.create(
            equipment_instance=self.instance1,
            borrowed_by=self.user1,
            due_date=date.today() - timedelta(days=5),
            received_at=timezone.now() - timedelta(days=10),
        )

        with patch.object(EquipmentNotification, 'send') as mock_send:
            result = notify_overdue_equipment_owners()

            assert mock_send.call_count == 1

            call_args = mock_send.call_args[0][0]
            assert "user1" in call_args
            assert "1 overdue equipment item(s)" in call_args
            assert "Laptop" in call_args

            assert result["total_overdue_items"] == 1
            assert result["users_count"] == 1
            assert result["notifications_sent"] == 1
            assert "user1" in result["notifications_by_user"]

    def test_multiple_overdue_items_same_user(self):
        BorrowedEquipment.objects.create(
            equipment_instance=self.instance1,
            borrowed_by=self.user1,
            due_date=date.today() - timedelta(days=5),
            received_at=timezone.now() - timedelta(days=10),
        )
        BorrowedEquipment.objects.create(
            equipment_instance=self.instance2,
            borrowed_by=self.user1,
            due_date=date.today() - timedelta(days=3),
            received_at=timezone.now() - timedelta(days=8),
        )

        with patch.object(EquipmentNotification, 'send') as mock_send:
            result = notify_overdue_equipment_owners()

            assert mock_send.call_count == 2

            for call in mock_send.call_args_list:
                message = call[0][0]
                assert "2 overdue equipment item(s)" in message

            assert result["total_overdue_items"] == 2
            assert result["users_count"] == 1
            assert result["notifications_sent"] == 2

    def test_multiple_users_with_overdue_items(self):
        BorrowedEquipment.objects.create(
            equipment_instance=self.instance1,
            borrowed_by=self.user1,
            due_date=date.today() - timedelta(days=5),
            received_at=timezone.now() - timedelta(days=10),
        )

        BorrowedEquipment.objects.create(
            equipment_instance=self.instance2,
            borrowed_by=self.user2,
            due_date=date.today() - timedelta(days=2),
            received_at=timezone.now() - timedelta(days=7),
        )

        with patch.object(EquipmentNotification, 'send') as mock_send:
            result = notify_overdue_equipment_owners()

            assert mock_send.call_count == 2

            messages = [call[0][0] for call in mock_send.call_args_list]
            usernames = [msg for msg in messages if "user1" in msg or "user2" in msg]
            assert len(usernames) == 2

            assert result["total_overdue_items"] == 2
            assert result["users_count"] == 2
            assert result["notifications_sent"] == 2

    def test_no_notification_for_not_overdue(self):
        BorrowedEquipment.objects.create(
            equipment_instance=self.instance1,
            borrowed_by=self.user1,
            due_date=date.today() + timedelta(days=5),
            received_at=timezone.now() - timedelta(days=2),
        )

        with patch.object(EquipmentNotification, 'send') as mock_send:
            result = notify_overdue_equipment_owners()

            assert mock_send.call_count == 0

            assert result["total_overdue_items"] == 0
            assert result["users_count"] == 0
            assert result["notifications_sent"] == 0

    def test_no_notification_for_returned_equipment(self):
        BorrowedEquipment.objects.create(
            equipment_instance=self.instance1,
            borrowed_by=self.user1,
            due_date=date.today() - timedelta(days=5),
            received_at=timezone.now() - timedelta(days=10),
            returned_at=timezone.now() - timedelta(days=1),
        )

        with patch.object(EquipmentNotification, 'send') as mock_send:
            result = notify_overdue_equipment_owners()

            assert mock_send.call_count == 0
            assert result["notifications_sent"] == 0

    def test_no_notification_for_inactive_equipment(self):
        BorrowedEquipment.objects.create(
            equipment_instance=self.instance1,
            borrowed_by=self.user1,
            due_date=date.today() - timedelta(days=5),
            received_at=timezone.now() - timedelta(days=10),
            is_active=False,
        )

        with patch.object(EquipmentNotification, 'send') as mock_send:
            result = notify_overdue_equipment_owners()

            assert mock_send.call_count == 0
            assert result["notifications_sent"] == 0

    def test_equipment_without_notifications(self):
        equipment3 = Equipment.objects.create(
            name="Monitor",
            manufacturers="Samsung",
            supplier="TechSupply",
        )
        instance = EquipmentInstance.objects.create(
            equipment=equipment3,
            asset_code="MONITOR001",
        )

        BorrowedEquipment.objects.create(
            equipment_instance=instance,
            borrowed_by=self.user1,
            due_date=date.today() - timedelta(days=5),
            received_at=timezone.now() - timedelta(days=10),
        )

        with patch.object(EquipmentNotification, 'send') as mock_send:
            result = notify_overdue_equipment_owners()

            assert mock_send.call_count == 0

            assert result["total_overdue_items"] == 1
            assert result["users_count"] == 1
            assert result["notifications_sent"] == 0

    def test_query_efficiency_no_n_plus_1(self):
        equipment_list = []
        for i in range(3):
            equipment = Equipment.objects.create(
                name=f"Equipment{i}",
                manufacturers=f"Manufacturer{i}",
                supplier=f"Supplier{i}",
            )
            EquipmentNotification.objects.create(
                equipment=equipment,
                channel=EquipmentNotification.Channels.EMAIL,
                recipient=f"owner{i}@example.com",
            )
            equipment_list.append(equipment)

        for i in range(6):
            instance = EquipmentInstance.objects.create(
                equipment=equipment_list[i % 3],
                asset_code=f"ASSET{i:03d}",
            )
            BorrowedEquipment.objects.create(
                equipment_instance=instance,
                borrowed_by=self.user1,
                due_date=date.today() - timedelta(days=1),
                received_at=timezone.now() - timedelta(days=5),
            )

        with patch.object(EquipmentNotification, 'send'):
            from django.db import connection, reset_queries
            from django.test.utils import CaptureQueriesContext

            reset_queries()
            with CaptureQueriesContext(connection) as context:
                result = notify_overdue_equipment_owners()

                assert len(context.captured_queries) <= 2, (
                    f"Query count {len(context.captured_queries)} indicates N+1 problem"
                )
                assert result["total_overdue_items"] == 6
