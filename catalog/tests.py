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


class ProductPagesTests(TestCase):
    """Проверки списка товаров и страницы товара."""

    def setUp(self) -> None:
        """Создать категорию и товар с длинным описанием."""
        self.category = Category.objects.create(name="Смартфоны", description="Телефоны")
        self.product = Product.objects.create(
            name="Galaxy S25",
            description="Флагманский смартфон " * 10,
            category=self.category,
            price="79999.00",
        )

    def test_home_lists_products(self) -> None:
        """На главной товары выводятся циклом со ссылкой на страницу товара."""
        response = self.client.get(reverse("catalog:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Galaxy S25")
        self.assertContains(response, reverse("catalog:product_detail", args=[self.product.pk]))

    def test_home_truncates_description(self) -> None:
        """Описание в карточке обрезается до 100 символов."""
        response = self.client.get(reverse("catalog:home"))
        content = response.content.decode()

        self.assertNotIn(self.product.description, content)
        self.assertIn("…", content)

    def test_product_detail(self) -> None:
        """Страница товара показывает название, описание и цену."""
        response = self.client.get(f"/products/{self.product.pk}/")

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalog/product_detail.html")
        self.assertContains(response, "Galaxy S25")
        self.assertContains(response, "79999,00")
        self.assertContains(response, "Вернуться на главную")

    def test_product_detail_not_found(self) -> None:
        """Несуществующий товар даёт 404."""
        response = self.client.get("/products/9999/")

        self.assertEqual(response.status_code, 404)

    def test_base_template_and_navbar(self) -> None:
        """Все страницы используют базовый шаблон с общим меню."""
        for url in ("/", "/contacts/", f"/products/{self.product.pk}/", "/products/create/"):
            response = self.client.get(url)
            template_names = [template.name for template in response.templates]

            self.assertIn("catalog/base.html", template_names)
            self.assertContains(response, "Добавить товар")


class ProductCreateTests(TestCase):
    """Проверки формы создания товара."""

    def setUp(self) -> None:
        """Создать категорию для формы."""
        self.category = Category.objects.create(name="Ноутбуки", description="ПК")

    def test_form_page(self) -> None:
        """Форма доступна по адресу и содержит обязательные поля."""
        response = self.client.get(reverse("catalog:product_create"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalog/product_form.html")
        self.assertContains(response, "Сохранить")

    def test_create_product(self) -> None:
        """Корректная форма сохраняет товар и ведёт на его страницу."""
        response = self.client.post(
            reverse("catalog:product_create"),
            {
                "name": "IdeaPad 5",
                "description": "Ноутбук для учёбы и работы",
                "category": self.category.pk,
                "price": "64999.00",
            },
        )

        product = Product.objects.get(name="IdeaPad 5")
        self.assertRedirects(response, f"/products/{product.pk}/")
        self.assertEqual(product.category, self.category)

    def test_invalid_price(self) -> None:
        """Нулевая цена не проходит валидацию и товар не создаётся."""
        response = self.client.post(
            reverse("catalog:product_create"),
            {
                "name": "IdeaPad 5",
                "description": "Ноутбук для учёбы",
                "category": self.category.pk,
                "price": "0",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Цена должна быть больше нуля")
        self.assertFalse(Product.objects.filter(name="IdeaPad 5").exists())

    def test_empty_fields(self) -> None:
        """Пустые название и описание не проходят валидацию."""
        response = self.client.post(
            reverse("catalog:product_create"),
            {"name": "", "description": "", "category": self.category.pk, "price": "100.00"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Обязательное поле")
        self.assertEqual(Product.objects.count(), 0)
