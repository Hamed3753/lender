import datetime

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from apps.borrow.models import BorrowedEquipment, EquipmentInstance
from apps.equipment.models import Equipment


class BorrowedEquipmentTests(APITestCase):
    def setUp(self):
        self.user0 = User.objects.create_user(
            username="user0",
        )
        self.user1 = User.objects.create_user(
            username="user1",
            is_staff=True,
        )
        Token.objects.create(
            user=self.user0,
            key="user0Token",
        )
        Token.objects.create(
            user=self.user1,
            key="user1Token",
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.user1.auth_token.key}",
        )
        equipment = Equipment.objects.create(
            name="Tornado Tester",
            manufacturers="Ben Darnell",
            supplier="tornadoweb",
        )
        self.equipment_instance = EquipmentInstance.objects.create(
            equipment=equipment,
            asset_code="0",
        )

    def _create_borrowed_equipment(
            self,
            reserved_at: datetime.datetime,
            received_at: datetime.datetime | None = None,
            returned_at: datetime.datetime | None = None,
    ) -> BorrowedEquipment:
        return BorrowedEquipment.objects.create(
            borrowed_by=self.user0,
            equipment_instance=self.equipment_instance,
            reserved_at=reserved_at,
            received_at=received_at,
            returned_at=returned_at,
        )

    def _fetch_api(
            self,
            user: User,
            borrowed_equipment_id: int,
            client=None,
    ) -> tuple[int, dict]:
        client = client or self.client
        response = client.post(
            path="/borrow/receive/",
            data={"id": borrowed_equipment_id},
            format='json',
        )
        return response.status_code, response.json()

    def test_staff_user_is_required(self):
        borrowed_equipment = self._create_borrowed_equipment(
            reserved_at=timezone.now() - datetime.timedelta(days=2),
        )
        assert borrowed_equipment.borrowed_by == self.user0
        assert not self.user0.is_staff
        client = self.client_class()
        client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.user0.auth_token.key}",
        )
        status_code, _ = self._fetch_api(self.user0, borrowed_equipment.id, client)
        assert status_code == status.HTTP_403_FORBIDDEN

    def test_reserved_equipment(self):
        borrowed_equipment = self._create_borrowed_equipment(
            reserved_at=timezone.now() - datetime.timedelta(days=2),
        )
        assert borrowed_equipment.borrowed_by == self.user0
        assert (
                BorrowedEquipment.objects.get(
                    pk=borrowed_equipment.id,
                ).received_at
                is None
        )
        assert not self.user0.is_staff
        before_call = timezone.now()
        status_code, body = self._fetch_api(self.user0, borrowed_equipment.id)
        after_call = timezone.now()
        assert status_code == status.HTTP_200_OK
        assert body["code"] == "ok"
        assert (
                before_call
                < BorrowedEquipment.objects.get(pk=borrowed_equipment.id).received_at
                < after_call
        )

    def test_received_equipment(self):
        borrowed_equipment = self._create_borrowed_equipment(
            reserved_at=timezone.now() - datetime.timedelta(days=2),
            received_at=timezone.now() - datetime.timedelta(days=1.5),
        )
        assert borrowed_equipment.borrowed_by == self.user0
        assert not self.user0.is_staff
        status_code, body = self._fetch_api(self.user0, borrowed_equipment.id)
        assert status_code == status.HTTP_400_BAD_REQUEST
        assert body["code"] == "alreadyReceived"

    def test_inactive_equipment(self):
        borrowed_equipment = self._create_borrowed_equipment(
            reserved_at=timezone.now() - datetime.timedelta(days=2),
        )
        borrowed_equipment.is_active = False
        borrowed_equipment.save()
        assert borrowed_equipment.borrowed_by == self.user0
        assert not borrowed_equipment.is_active
        status_code, body = self._fetch_api(self.user0, borrowed_equipment.id)
        assert status_code == status.HTTP_400_BAD_REQUEST
        assert body["code"] == "inactiveEquipment"

    def test_invalid_input(self):
        response = self.client.post(path="/borrow/receive/", data={}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "missingParameter"

        response = self.client.post(path="/borrow/receive/", data={"id": "invalid"}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "invalidParameter"

        response = self.client.post(path="/borrow/receive/", data={"id": -1}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "invalidParameter"
