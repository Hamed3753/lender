from django.urls import path

from . import views

urlpatterns = [
    path("get_manufacturer_equipment/", views.get_manufacturer_equipment),
]
