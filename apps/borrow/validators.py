from pydantic import BaseModel, Field, field_validator


class ReserveEquipmentRequest(BaseModel):
    equipment_id: int = Field(
        ...,
        description="ID of the equipment to reserve",
        gt=0,
    )

    @field_validator("equipment_id")
    @classmethod
    def validate_equipment_id(cls, v):
        if v <= 0:
            raise ValueError("equipment_id must be a positive integer")
        return v


class ReceiveEquipmentRequest(BaseModel):
    id: int = Field(
        ...,
        description="ID of the borrowed equipment to mark as received",
        gt=0,
    )

    @field_validator("id")
    @classmethod
    def validate_id(cls, v):
        if v <= 0:
            raise ValueError("id must be a positive integer")
        return v
