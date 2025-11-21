from django.contrib import admin

from apps.equipment.models import (
    Equipment,
    EquipmentCategory,
    EquipmentNotification,
)


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    pass


@admin.register(EquipmentCategory)
class EquipmentCategoryAdmin(admin.ModelAdmin):
    pass


@admin.register(EquipmentNotification)
class EquipmentNotificationAdmin(admin.ModelAdmin):
    pass
