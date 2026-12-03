from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import Food, FoodCategory


class FoodListAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        drinks = FoodCategory.objects.create(name_ru="Напитки", order_id=10)
        FoodCategory.objects.create(name_ru="Пустая категория", order_id=20)
        hidden_category = FoodCategory.objects.create(
            name_ru="Только скрытые блюда",
            order_id=30,
        )

        tea = Food.objects.create(
            category=drinks,
            internal_code=100,
            code=1,
            name_ru="Чай",
            cost=Decimal("123.00"),
            is_publish=True,
        )
        cola = Food.objects.create(
            category=drinks,
            internal_code=200,
            code=2,
            name_ru="Кола",
            cost=Decimal("123.00"),
            is_publish=True,
        )
        Food.objects.create(
            category=drinks,
            internal_code=300,
            code=3,
            name_ru="Скрытый напиток",
            cost=Decimal("123.00"),
            is_publish=False,
        )
        Food.objects.create(
            category=hidden_category,
            internal_code=400,
            code=4,
            name_ru="Скрытое блюдо",
            cost=Decimal("123.00"),
            is_publish=False,
        )
        tea.additional.add(cola)

    def test_returns_only_categories_and_foods_with_published_foods(self):
        response = self.client.get(reverse("food-list"))

        self.assertEqual(response.status_code, 200)
        categories = response.json()
        self.assertEqual(len(categories), 1)
        self.assertEqual(categories[0]["name_ru"], "Напитки")
        self.assertEqual(
            [food["internal_code"] for food in categories[0]["foods"]],
            [100, 200],
        )

    def test_preserves_price_and_additional_codes(self):
        response = self.client.get(reverse("food-list"))

        tea = response.json()[0]["foods"][0]
        self.assertEqual(tea["cost"], "123.00")
        self.assertEqual(tea["additional"], [200])

    def test_query_count_does_not_grow_with_menu_size(self):
        for category_number in range(2, 5):
            category = FoodCategory.objects.create(
                name_ru=f"Категория {category_number}",
                order_id=category_number * 10,
            )
            for food_number in range(3):
                Food.objects.create(
                    category=category,
                    internal_code=category_number * 1000 + food_number,
                    code=food_number,
                    name_ru=f"Блюдо {category_number}-{food_number}",
                    cost=Decimal("123.00"),
                    is_publish=True,
                )

        with self.assertNumQueries(3):
            response = self.client.get(reverse("food-list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 4)