"""Кастомная команда загрузки тестовых данных каталога."""

from django.core.management import call_command
from django.core.management.base import BaseCommand

from catalog.models import Category, Product


class Command(BaseCommand):
    """Удаляет текущие данные и загружает категории и продукты из фикстур."""

    help = "Очищает таблицы каталога и загружает тестовые данные из фикстур"

    def handle(self, *args: object, **options: object) -> None:
        """Удалить старые записи и применить фикстуры categories и products."""
        products_deleted, _ = Product.objects.all().delete()
        categories_deleted, _ = Category.objects.all().delete()
        self.stdout.write(f"Удалено продуктов: {products_deleted}, категорий: {categories_deleted}")

        call_command("loaddata", "categories", verbosity=0)
        call_command("loaddata", "products", verbosity=0)

        self.stdout.write(
            self.style.SUCCESS(
                f"Загружено категорий: {Category.objects.count()}, "
                f"продуктов: {Product.objects.count()}"
            )
        )
