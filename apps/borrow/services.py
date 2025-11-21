from .models import EquipmentInstance
from django.contrib.auth.models import User


def user_reserves_equipment(user: User, equipment_id: int | str):
    equipment_instances = EquipmentInstance.objects.filter(
        equipment_id=equipment_id
    ).select_related("equipment")
    ...
