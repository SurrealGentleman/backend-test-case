from django.contrib import admin

from .models import Food, FoodCategory


@admin.register(FoodCategory)
class FoodCategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name_ru", "order_id")
    list_display_links = ("name_ru",)
    list_editable = ("order_id",)
    search_fields = ("name_ru", "name_en", "name_ch")
    ordering = ("order_id", "id")


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name_ru",
        "category",
        "internal_code",
        "cost",
        "is_publish",
    )
    list_display_links = ("name_ru",)
    list_editable = ("is_publish",)
    list_filter = ("is_publish", "is_vegan", "is_special", "category")
    search_fields = ("name_ru", "category__name_ru")
    autocomplete_fields = ("category", "additional")
    list_select_related = ("category",)
    ordering = ("category__order_id", "id")
