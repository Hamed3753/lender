from django.urls import path

from . import views

urlpatterns = [
    path("reserve/", views.ReserveEquipmentView.as_view()),
    path("receive/", views.ReceiveEquipmentView.as_view()),
]
