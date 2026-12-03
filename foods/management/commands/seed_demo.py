from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from foods.models import Food, FoodCategory


class Command(BaseCommand):
    help = "Создать демонстрационные категории и блюда"

    @transaction.atomic
    def handle(self, *args, **options):
        drinks, _ = FoodCategory.objects.update_or_create(
            name_ru="Демо: Напитки",
            defaults={"order_id": 10},
        )
        FoodCategory.objects.update_or_create(
            name_ru="Демо: Пустая категория",
            defaults={"order_id": 20},
        )
        hidden_category, _ = FoodCategory.objects.update_or_create(
            name_ru="Демо: Только скрытые блюда",
            defaults={"order_id": 30},
        )

        def save_food(internal_code, category, code, name, published=True):
            food, _ = Food.objects.update_or_create(
                internal_code=internal_code,
                defaults={
                    "category": category,
                    "code": code,
                    "name_ru": name,
                    "description_ru": f"{name}, демонстрационное блюдо",
                    "cost": Decimal("123.00"),
                    "is_publish": published,
                    "is_vegan": False,
                    "is_special": False,
                },
            )
            return food

        tea = save_food(910001, drinks, 1, "Демо: Чай")
        cola = save_food(910002, drinks, 2, "Демо: Кола")
        hidden_drink = save_food(
            910003, drinks, 3, "Демо: Скрытый напиток", published=False
        )
        hidden_food = save_food(
            910004,
            hidden_category,
            4,
            "Демо: Скрытое блюдо",
            published=False,
        )

        tea.additional.set([cola])
        cola.additional.clear()
        hidden_drink.additional.clear()
        hidden_food.additional.clear()

        self.stdout.write(self.style.SUCCESS("Демонстрационные данные готовы."))