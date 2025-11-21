import os
import uuid
from random import randint

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lender.settings")
django.setup()


def main():
    from django.contrib.auth.models import User
    from faker import Faker
    from model_bakery.recipe import Recipe, foreign_key

    from apps.equipment.models import Equipment, EquipmentCategory
    from apps.borrow.models import BorrowedEquipment, EquipmentInstance

    fake = Faker()
    for c in [
        "audio",
        "lighting",
        "video",
        "networking",
        "measurement",
        "safety",
    ]:
        EquipmentCategory.objects.create(name=c)
    for _ in range(100):
        equipment = Recipe(
            Equipment,
            name=fake.sentence(nb_words=3),
            manufacturers=fake.company(),
            categories=[EquipmentCategory.objects.all().order_by("?").first()],
            supplier=fake.company(),
        )
        instances = []
        for i in range(randint(0, 5)):
            instances.append(
                Recipe(
                    EquipmentInstance,
                    equipment=foreign_key(equipment),
                    asset_code=uuid.uuid4().hex,
                )
            )
        for i in instances:
            i.make()
        if not instances:
            equipment.make()

    for _ in range(200):
        data = fake.simple_profile()
        data["username"] = uuid.uuid4().hex
        first_name, last_name, *_ = data["name"].split()
        User.objects.get_or_create(
            username=data["username"],
            first_name=first_name,
            last_name=last_name,
            email=data["mail"],
        )

    for _ in range(150):
        borrowed_equipment = Recipe(
            BorrowedEquipment,
            equipment_instance=EquipmentInstance.objects.all().order_by("?").first(),
            borrowed_by=User.objects.all().order_by("?").first(),
        )
        borrowed_equipment.make()


if __name__ == "__main__":
    main()
