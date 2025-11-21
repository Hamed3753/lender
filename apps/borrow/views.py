from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from . import errors
from .services import user_reserves_equipment


@api_view(["POST"])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def reserve_equipment(request):
    user = request.user
    equipment_id = request.data.get("equipmentId")

    try:
        borrowed_equipment_id = user_reserves_equipment(user, equipment_id)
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
