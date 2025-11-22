from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from apps.borrow.models import BorrowedEquipment, EquipmentInstance
from apps.equipment.models import Equipment


class ReserveEquipmentTests(APITestCase):
    def setUp(self):
        self.user0 = User.objects.create_user(username="user0")
        Token.objects.create(user=self.user0, key="user0Token")
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.user0.auth_token.key}")

        self.equipment = Equipment.objects.create(
            name="Test Equipment",
            manufacturers="Test Manufacturer",
            supplier="Test Supplier",
        )
        self.equipment_instance = EquipmentInstance.objects.create(
            equipment=self.equipment,
            asset_code="TEST001",
            status=EquipmentInstance.Status.AVAILABLE,
        )

    def test_successful_reservation(self):
        response = self.client.post(
            "/borrow/reserve/",
            {"equipment_id": self.equipment.id},
            format='json',
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["code"] == "ok"
        assert "borrowedEquipmentId" in response.json()

        borrowed_equipment = BorrowedEquipment.objects.get(
            id=response.json()["borrowedEquipmentId"]
        )
        assert borrowed_equipment.borrowed_by == self.user0
        assert borrowed_equipment.equipment_instance == self.equipment_instance
        assert borrowed_equipment.is_active

        self.equipment_instance.refresh_from_db()
        assert self.equipment_instance.status == EquipmentInstance.Status.RESERVED

    def test_equipment_not_found(self):
        response = self.client.post(
            "/borrow/reserve/",
            {"equipment_id": 99999},
            format='json',
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "equipmentNotFound"

    def test_no_available_instances(self):
        self.equipment_instance.status = EquipmentInstance.Status.BORROWED
        self.equipment_instance.save()

        response = self.client.post(
            "/borrow/reserve/",
            {"equipment_id": self.equipment.id},
            format='json',
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "noAvailableInstance"

    def test_user_limit_reached(self):
        for i in range(3):
            instance = EquipmentInstance.objects.create(
                equipment=self.equipment,
                asset_code=f"LIMIT{i}",
                status=EquipmentInstance.Status.AVAILABLE,
            )
            BorrowedEquipment.objects.create(
                borrowed_by=self.user0,
                equipment_instance=instance,
                reserved_at=timezone.now(),
                is_active=True,
            )

        EquipmentInstance.objects.create(
            equipment=self.equipment,
            asset_code="NEW001",
            status=EquipmentInstance.Status.AVAILABLE,
        )

        response = self.client.post(
            "/borrow/reserve/",
            {"equipment_id": self.equipment.id},
            format='json',
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "borrowLimitReached"

    def test_requires_authentication(self):
        self.client.credentials()

        response = self.client.post(
            "/borrow/reserve/",
            {"equipment_id": self.equipment.id},
            format='json',
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_invalid_input(self):
        response = self.client.post("/borrow/reserve/", {}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "missingParameter"

        response = self.client.post("/borrow/reserve/", {"equipment_id": "invalid"}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "invalidParameter"

        response = self.client.post("/borrow/reserve/", {"equipment_id": -1}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "invalidParameter"

        response = self.client.post("/borrow/reserve/", {"equipment_id": 0}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "invalidParameter"
