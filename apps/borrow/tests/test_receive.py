import datetime

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from apps.equipment.models import Equipment
from apps.borrow.models import BorrowedEquipment, EquipmentInstance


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
    ) -> int:
        return BorrowedEquipment.objects.create(
            borrowed_by=self.user0,
            reserved_at=reserved_at,
            received_at=received_at,
            returned_at=returned_at,
        ).id

    def _fetch_api(
        self,
        user: User,
        borrowed_equipment_id: int,
        client=None,
    ) -> tuple[int, dict]:
        """return `status code` and response `response body`"""
        client or self.client
        response = client.post(
            path="/borrow/receive/", data={"id": borrowed_equipment_id}
        )
        return response.status_code, response.json()

    def test_staff_user_is_required(self):
        borrowed_equipment_id = self._create_borrowed_equipment(
            reserved_at=timezone.now() - datetime.timedelta(days=2),
        )
        assert self.borrowed_equipment0.borrowed_by == self.user0
        assert not self.user0.is_staff
        client = self.client_class()
        client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.user0.auth_token.key}",
        )
        status_code, _ = self._fetch_api(self.user0, borrowed_equipment_id, client)
        assert status_code == status.HTTP_403_FORBIDDEN

    def test_reserved_equipment(self):
        borrowed_equipment_id = self._create_borrowed_equipment(
            reserved_at=timezone.now() - datetime.timedelta(days=2),
        )
        assert self.borrowed_equipment0.borrowed_by == self.user0
        assert (
            BorrowedEquipment.objects.get(
                pk=borrowed_equipment_id,
            ).received_at
            is None
        )
        assert not self.user0.is_staff
        before_call = timezone.now()
        status_code, body = self._fetch_api(self.user0, borrowed_equipment_id)
        after_call = timezone.now()
        assert status_code == status.HTTP_200_OK
        assert body["code"] == "ok"
        assert (
            before_call
            < BorrowedEquipment.objects.get(pk=borrowed_equipment_id).received_at
            < after_call
        )

    def test_received_equipment(self):
        borrowed_equipment_id = self._create_borrowed_equipment(
            reserved_at=timezone.now() - datetime.timedelta(days=2),
            received_at=timezone.now() - datetime.timedelta(days=1.5),
        )
        assert self.borrowed_equipment0.borrowed_by == self.user0
        assert not self.user0.is_staff
        status_code, body = self._fetch_api(self.user0, borrowed_equipment_id)
        assert status_code == status.HTTP_400_BAD_REQUEST
        assert body["code"] == "alreadyReceived"

    def test_returned_equipment(self):
        borrowed_equipment_id = self._create_borrowed_equipment(
            reserved_at=timezone.now() - datetime.timedelta(days=2),
            received_at=timezone.now() - datetime.timedelta(days=1.5),
            return_at=timezone.now() - datetime.timedelta(days=0.5),
        )
        assert self.borrowed_equipment0.borrowed_by == self.user0
        assert not self.user0.is_staff
        status_code, body = self._fetch_api(self.user0, borrowed_equipment_id)
        assert status_code == status.HTTP_400_BAD_REQUEST
        assert body["code"] == "returnedEquipment"
