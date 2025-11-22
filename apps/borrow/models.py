from datetime import timedelta

from django.contrib.auth.models import User
from django.db import models
from django.utils.timezone import now

from apps.equipment.models import Equipment


class EquipmentInstance(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        RESERVED = "reserved", "Reserved"
        BORROWED = "borrowed", "Borrowed"

    equipment = models.ForeignKey(
        Equipment,
        related_name="equipment_instances",
        on_delete=models.CASCADE,
    )
    asset_code = models.CharField(max_length=32, unique=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
        db_index=True,
    )


def default_due_date():
    return now() + timedelta(days=7)


class BorrowedEquipment(models.Model):
    equipment_instance = models.ForeignKey(EquipmentInstance, on_delete=models.PROTECT)
    borrowed_by = models.ForeignKey(User, on_delete=models.PROTECT)
    reserved_at = models.DateTimeField(auto_now_add=True)
    received_at = models.DateTimeField(null=True, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)
    due_date = models.DateField(default=default_due_date)
    is_active = models.BooleanField(default=True, db_index=True)
