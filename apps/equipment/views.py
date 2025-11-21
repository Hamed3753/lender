from django.db.models import Count
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import models


@api_view(["GET"])
def get_manufacturer_equipment(request):
    manufacturer_name = request.GET.get("manufacturer_name")
    if manufacturer_name is None or "," in manufacturer_name:
        return Response(
            {
                "code": "failed",
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    equipment_items = [
        {
            "id": equipment["id"],
            "name": equipment["name"],
            "numberOfUnits": equipment["equipment_instances__count"],
        }
        for equipment in models.Equipment.objects.filter(
            manufacturers__contains=manufacturer_name,
        )
        .annotate(Count("equipment_instances"))
        .values(
            "id",
            "name",
            "manufacturers",
            "equipment_instances__count",
        )
        if manufacturer_name in equipment["manufacturers"].split(",")
    ]
    return Response(
        {
            "code": "ok",
            "equipment": equipment_items,
        }
    )
