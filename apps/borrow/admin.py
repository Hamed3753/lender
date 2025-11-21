from django.contrib import admin

from .models import BorrowedEquipment, EquipmentInstance

admin.site.register(EquipmentInstance)
admin.site.register(BorrowedEquipment)
