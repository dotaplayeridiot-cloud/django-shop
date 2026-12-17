"""Тесты страниц, моделей, админки и кастомной команды."""

from io import StringIO

from django.contrib import admin
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from catalog.models import Category, Product


class CatalogPagesTests(TestCase):
    """Проверки главной страницы и страницы контактов."""

    def test_home_page(self) -> None:
        """Главная страница отвечает 200 и рендерит свой шаблон."""
        response = self.client.get(reverse("catalog:home"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalog/home.html")
        self.assertContains(response, "SkyShop")

    def test_home_page_alternative_url(self) -> None:
        """Страница доступна по адресу /home/."""
        response = self.client.get("/home/")

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalog/home.html")

    def test_contacts_page(self) -> None:
        """Страница контактов отвечает 200 и рендерит свой шаблон."""
        response = self.client.get("/contacts/")

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalog/contacts.html")
        self.assertContains(response, "Контакты")

    def test_urls_end_with_slash(self) -> None:
        """Адреса без слэша перенаправляются на адрес со слэшем."""
        response = self.client.get("/contacts")

        self.assertEqual(response.status_code, 301)


class CatalogModelsTests(TestCase):
    """Проверки моделей Category и Product."""

    def test_category_str(self) -> None:
        """Строковое представление категории — её название."""
        category = Category.objects.create(name="Смартфоны", description="Телефоны")

        self.assertEqual(str(category), "Смартфоны")

    def test_product_str_and_category_link(self) -> None:
        """Продукт связан с категорией и печатает своё название."""
        category = Category.objects.create(name="Ноутбуки", description="Портативные ПК")
        product = Product.objects.create(
            name="IdeaPad 5",
            description="Ноутбук для учёбы",
            category=category,
            price="64999.00",
        )

        self.assertEqual(str(product), "IdeaPad 5")
        self.assertEqual(product.category, category)
        self.assertIn(product, category.products.all())

    def test_timestamps_are_filled(self) -> None:
        """Даты создания и изменения заполняются автоматически."""
        category = Category.objects.create(name="Наушники")
        product = Product.objects.create(name="AirPods", category=category, price="24999.00")

        self.assertIsNotNone(product.created_at)
        self.assertIsNotNone(product.updated_at)

    def test_verbose_names(self) -> None:
        """У моделей заданы человекочитаемые имена."""
        self.assertEqual(Category._meta.verbose_name, "категория")
        self.assertEqual(Category._meta.verbose_name_plural, "категории")
        self.assertEqual(Product._meta.verbose_name, "продукт")
        self.assertEqual(Product._meta.verbose_name_plural, "продукты")

    def test_admin_registration(self) -> None:
        """Обе модели зарегистрированы в админке с нужными настройками."""
        self.assertTrue(admin.site.is_registered(Category))
        self.assertTrue(admin.site.is_registered(Product))

        product_admin = admin.site._registry[Product]
        self.assertEqual(product_admin.list_display, ("id", "name", "price", "category"))
        self.assertEqual(product_admin.list_filter, ("category",))
        self.assertEqual(product_admin.search_fields, ("name", "description"))


class LoadTestDataCommandTests(TestCase):
    """Проверки кастомной команды загрузки тестовых данных."""

    def test_command_replaces_data(self) -> None:
        """Команда удаляет старые записи и загружает данные из фикстур."""
        old_category = Category.objects.create(name="Старая категория")
        Product.objects.create(name="Старый продукт", category=old_category, price="100.00")

        output = StringIO()
        call_command("load_test_data", stdout=output)

        self.assertEqual(Category.objects.count(), 4)
        self.assertEqual(Product.objects.count(), 4)
        self.assertFalse(Category.objects.filter(name="Старая категория").exists())
        self.assertEqual(Product.objects.filter(category__name="Смартфоны").count(), 2)
        self.assertIn("Загружено категорий: 4", output.getvalue())
