"""Настройки административной панели каталога."""

from django.contrib import admin

from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Админка категорий: id и название в списке."""

    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Админка продуктов: поля, фильтр по категории, поиск и публикация."""

    list_display = ("id", "name", "price", "category", "owner", "is_published")
    list_filter = ("category", "is_published")
    search_fields = ("name", "description")
    raw_id_fields = ("owner",)
