from pydantic import ValidationError
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.parsers import JSONParser
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import errors
from .services import receive_borrowed_equipment, user_reserves_equipment
from .validators import ReceiveEquipmentRequest, ReserveEquipmentRequest


class ReserveEquipmentView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser]

    def post(self, request):
        try:
            validated_data = ReserveEquipmentRequest.model_validate(request.data)
        except ValidationError as e:
            errors_dict = e.errors()
            first_error = errors_dict[0] if errors_dict else {}
            message = first_error.get("msg", "Validation error")
            code = "missingParameter" if first_error.get("type") == "missing" else "invalidParameter"

            return Response(
                {
                    "code": code,
                    "message": message,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            borrowed_equipment_id = user_reserves_equipment(request.user, validated_data.equipment_id)
        except errors.BorrowingError as e:
            return Response(
                {
                    "code": e.code,
                    "message": errors.get_message_from_code(e.code),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "code": "ok",
                "borrowedEquipmentId": borrowed_equipment_id,
            }
        )


class ReceiveEquipmentView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAdminUser]
    parser_classes = [JSONParser]

    def post(self, request):
        try:
            validated_data = ReceiveEquipmentRequest.model_validate(request.data)
        except ValidationError as e:
            errors_dict = e.errors()
            first_error = errors_dict[0] if errors_dict else {}
            message = first_error.get("msg", "Validation error")
            code = "missingParameter" if first_error.get("type") == "missing" else "invalidParameter"

            return Response(
                {
                    "code": code,
                    "message": message,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            borrowed_equipment = receive_borrowed_equipment(validated_data.id)
        except errors.ReceivingError as e:
            status_code = (
                status.HTTP_404_NOT_FOUND
                if e.code == "notFound"
                else status.HTTP_400_BAD_REQUEST
            )
            return Response(
                {
                    "code": e.code,
                    "message": errors.get_message_from_code(e.code),
                },
                status=status_code,
            )

        return Response(
            {
                "code": "ok",
                "message": f"Equipment received and needs to be returned by {borrowed_equipment.due_date}",
            }
        )
