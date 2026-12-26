"""Тесты страниц, моделей, админки и кастомной команды."""

from io import StringIO

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from catalog.models import Category, Product

User = get_user_model()


def create_logged_in_user(test_case: TestCase) -> object:
    """Создать пользователя и авторизовать его в клиенте теста."""
    user = get_user_model().objects.create_user(
        username="user@example.com",
        email="user@example.com",
        password="secret12345",
    )
    test_case.client.force_login(user)
    return user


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
        self.assertEqual(
            product_admin.list_display, ("id", "name", "price", "category", "owner", "is_published")
        )
        self.assertEqual(product_admin.list_filter, ("category", "is_published"))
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
        """Создать пользователя, категорию и товар с длинным описанием."""
        create_logged_in_user(self)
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
        """Создать пользователя и категорию для формы."""
        self.user = create_logged_in_user(self)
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
        self.assertContains(response, "Цена не может быть отрицательной или равной нулю")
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

    def test_form_fields_are_styled(self) -> None:
        """Все поля формы получают классы Bootstrap, чекбокс — form-check-input."""
        response = self.client.get(reverse("catalog:product_create"))
        content = response.content.decode()

        self.assertIn("form-control", content)
        self.assertIn("form-select", content)

    def test_create_sets_owner(self) -> None:
        """При создании владельцем становится текущий пользователь."""
        self.client.post(
            reverse("catalog:product_create"),
            {
                "name": "Новый товар",
                "description": "Описание товара",
                "category": self.category.pk,
                "price": "100.00",
            },
        )

        product = Product.objects.get(name="Новый товар")
        self.assertEqual(product.owner, self.user)
        self.assertFalse(product.is_published)


class ProductValidationTests(TestCase):
    """Проверки запрещённых слов и цены в форме продукта."""

    def setUp(self) -> None:
        """Создать пользователя и категорию для формы."""
        create_logged_in_user(self)
        self.category = Category.objects.create(name="Аксессуары", description="Разное")

    def _post(self, name: str, description: str, price: str = "100.00") -> object:
        """Отправить форму с переданными значениями."""
        return self.client.post(
            reverse("catalog:product_create"),
            {"name": name, "description": description, "category": self.category.pk, "price": price},
        )

    def test_forbidden_word_in_name(self) -> None:
        """Запрещённое слово в названии блокирует создание (регистр не важен)."""
        response = self._post("Лучшее Казино", "Обычное описание")

        self.assertContains(response, "запрещённые слова")
        self.assertContains(response, "казино")
        self.assertEqual(Product.objects.count(), 0)

    def test_forbidden_word_in_description(self) -> None:
        """Запрещённое слово в описании блокирует создание."""
        response = self._post("Обычный товар", "Здесь КРИПТА и биржа")

        self.assertContains(response, "запрещённые слова")
        self.assertEqual(Product.objects.count(), 0)

    def test_allowed_text_passes(self) -> None:
        """Обычный текст проходит валидацию."""
        response = self._post("Смартфон", "Хороший смартфон для работы")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Product.objects.count(), 1)

    def test_negative_price(self) -> None:
        """Отрицательная цена не проходит валидацию с понятным сообщением."""
        response = self._post("Смартфон", "Хороший смартфон", price="-10.00")

        self.assertContains(response, "Цена не может быть отрицательной или равной нулю")
        self.assertEqual(Product.objects.count(), 0)


class ProductUpdateDeleteTests(TestCase):
    """Проверки редактирования и удаления товара."""

    def setUp(self) -> None:
        """Создать пользователя, категорию и товар."""
        self.user = create_logged_in_user(self)
        self.category = Category.objects.create(name="Ноутбуки", description="ПК")
        self.product = Product.objects.create(
            name="IdeaPad 5",
            description="Ноутбук для учёбы",
            category=self.category,
            price="64999.00",
            owner=self.user,
        )

    def test_update_page(self) -> None:
        """Форма редактирования открывается с данными товара."""
        response = self.client.get(reverse("catalog:product_update", args=[self.product.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Редактирование товара")
        self.assertContains(response, "IdeaPad 5")

    def test_update_product(self) -> None:
        """После редактирования товар сохраняется и открывается его страница."""
        response = self.client.post(
            reverse("catalog:product_update", args=[self.product.pk]),
            {
                "name": "IdeaPad 5 Pro",
                "description": "Обновлённый ноутбук",
                "category": self.category.pk,
                "price": "69999.00",
            },
        )

        self.product.refresh_from_db()
        self.assertRedirects(response, f"/products/{self.product.pk}/")
        self.assertEqual(self.product.name, "IdeaPad 5 Pro")
        self.assertEqual(str(self.product.price), "69999.00")

    def test_delete_page(self) -> None:
        """Страница подтверждения удаления открывается."""
        response = self.client.get(reverse("catalog:product_delete", args=[self.product.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Удалить товар?")

    def test_delete_product(self) -> None:
        """Удаление убирает товар и возвращает на главную."""
        response = self.client.post(reverse("catalog:product_delete", args=[self.product.pk]))

        self.assertRedirects(response, reverse("catalog:home"))
        self.assertFalse(Product.objects.filter(pk=self.product.pk).exists())


class ProductModerationTests(TestCase):
    """Права владельца и модератора на изменение, удаление и публикацию."""

    def setUp(self) -> None:
        """Создать владельца, постороннего пользователя, модератора и товар."""
        self.category = Category.objects.create(name="Смартфоны", description="Телефоны")
        self.owner = User.objects.create_user(
            username="owner@example.com", email="owner@example.com", password="secret12345"
        )
        self.stranger = User.objects.create_user(
            username="stranger@example.com", email="stranger@example.com", password="secret12345"
        )
        self.moderator = User.objects.create_user(
            username="moderator@example.com", email="moderator@example.com", password="secret12345"
        )

        call_command("create_groups")
        self.moderator.groups.add(Group.objects.get(name="Модератор продуктов"))

        self.product = Product.objects.create(
            name="Galaxy S25",
            description="Флагманский смартфон",
            category=self.category,
            price="79999.00",
            owner=self.owner,
            is_published=True,
        )

    def test_product_is_unpublished_by_default(self) -> None:
        """По умолчанию новый продукт не опубликован."""
        product = Product.objects.create(
            name="Новый", description="Описание", category=self.category, price="10.00"
        )

        self.assertFalse(product.is_published)
        self.assertIsNone(product.owner)

    def test_custom_permission_exists(self) -> None:
        """У модели объявлено право can_unpublish_product."""
        codes = [code for code, _ in Product._meta.permissions]

        self.assertIn("can_unpublish_product", codes)

    def test_owner_can_edit(self) -> None:
        """Владелец открывает форму редактирования."""
        self.client.force_login(self.owner)

        response = self.client.get(reverse("catalog:product_update", args=[self.product.pk]))

        self.assertEqual(response.status_code, 200)

    def test_stranger_cannot_edit(self) -> None:
        """Посторонний пользователь получает 403."""
        self.client.force_login(self.stranger)

        response = self.client.get(reverse("catalog:product_update", args=[self.product.pk]))

        self.assertEqual(response.status_code, 403)

    def test_stranger_cannot_delete(self) -> None:
        """Посторонний пользователь не может удалить товар."""
        self.client.force_login(self.stranger)

        response = self.client.post(reverse("catalog:product_delete", args=[self.product.pk]))

        self.assertEqual(response.status_code, 403)
        self.assertTrue(Product.objects.filter(pk=self.product.pk).exists())

    def test_moderator_can_edit_foreign_product(self) -> None:
        """Модератор редактирует чужой товар."""
        self.client.force_login(self.moderator)

        response = self.client.get(reverse("catalog:product_update", args=[self.product.pk]))

        self.assertEqual(response.status_code, 200)

    def test_moderator_can_delete_foreign_product(self) -> None:
        """Модератор удаляет чужой товар."""
        self.client.force_login(self.moderator)

        response = self.client.post(reverse("catalog:product_delete", args=[self.product.pk]))

        self.assertRedirects(response, reverse("catalog:home"))
        self.assertFalse(Product.objects.filter(pk=self.product.pk).exists())

    def test_moderator_can_unpublish(self) -> None:
        """Модератор снимает товар с публикации."""
        self.client.force_login(self.moderator)

        response = self.client.post(reverse("catalog:product_unpublish", args=[self.product.pk]))

        self.assertRedirects(response, f"/products/{self.product.pk}/")
        self.product.refresh_from_db()
        self.assertFalse(self.product.is_published)

    def test_moderator_can_publish(self) -> None:
        """Модератор публикует товар."""
        self.product.is_published = False
        self.product.save(update_fields=["is_published"])
        self.client.force_login(self.moderator)

        response = self.client.post(reverse("catalog:product_publish", args=[self.product.pk]))

        self.assertRedirects(response, f"/products/{self.product.pk}/")
        self.product.refresh_from_db()
        self.assertTrue(self.product.is_published)

    def test_stranger_cannot_unpublish(self) -> None:
        """Без права can_unpublish_product публикацию снять нельзя."""
        self.client.force_login(self.stranger)

        response = self.client.post(reverse("catalog:product_unpublish", args=[self.product.pk]))

        self.assertEqual(response.status_code, 403)
        self.product.refresh_from_db()
        self.assertTrue(self.product.is_published)

    def test_owner_sees_edit_button(self) -> None:
        """Владелец видит кнопки редактирования и удаления."""
        self.client.force_login(self.owner)

        response = self.client.get(f"/products/{self.product.pk}/")

        self.assertContains(response, "Редактировать")
        self.assertContains(response, "Удалить")

    def test_stranger_does_not_see_edit_button(self) -> None:
        """Посторонний не видит кнопок редактирования и удаления."""
        self.client.force_login(self.stranger)

        response = self.client.get(f"/products/{self.product.pk}/")

        self.assertNotContains(response, "Редактировать")
        self.assertNotContains(response, "Снять с публикации")

    def test_moderator_sees_unpublish_button(self) -> None:
        """Модератор видит кнопку снятия с публикации."""
        self.client.force_login(self.moderator)

        response = self.client.get(f"/products/{self.product.pk}/")

        self.assertContains(response, "Снять с публикации")
