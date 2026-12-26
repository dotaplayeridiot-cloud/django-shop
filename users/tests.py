"""Тесты пользователей: модель, регистрация, вход и доступ к товарам."""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AbstractUser
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from catalog.models import Category, Product

User = get_user_model()


class UserModelTests(TestCase):
    """Проверки кастомной модели пользователя."""

    def test_inherits_abstract_user(self) -> None:
        """Модель наследуется от AbstractUser."""
        self.assertTrue(issubclass(User, AbstractUser))

    def test_email_is_username_field(self) -> None:
        """Авторизация выполняется по полю email."""
        self.assertEqual(User.USERNAME_FIELD, "email")

    def test_extra_fields(self) -> None:
        """У пользователя есть аватар, телефон и страна."""
        user = User.objects.create_user(
            username="ivan@example.com",
            email="ivan@example.com",
            password="secret12345",
            phone="+79000000000",
            country="Россия",
        )

        self.assertEqual(user.phone, "+79000000000")
        self.assertEqual(user.country, "Россия")
        self.assertFalse(user.avatar)
        self.assertEqual(str(user), "ivan@example.com")
        self.assertEqual(user.username, "ivan@example.com")


class RegistrationTests(TestCase):
    """Проверки формы и контроллера регистрации."""

    def test_register_page(self) -> None:
        """Страница регистрации открывается анонимному пользователю."""
        response = self.client.get(reverse("users:register"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Регистрация")

    def test_register_user_and_send_email(self) -> None:
        """Регистрация создаёт пользователя и отправляет приветственное письмо."""
        response = self.client.post(
            reverse("users:register"),
            {
                "email": "new@example.com",
                "password1": "verysecret123",
                "password2": "verysecret123",
                "phone": "+79990000000",
                "country": "Россия",
            },
        )

        self.assertRedirects(response, reverse("users:login"))
        user = User.objects.get(email="new@example.com")
        self.assertEqual(user.country, "Россия")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("SkyShop", mail.outbox[0].subject)
        self.assertEqual(mail.outbox[0].to, ["new@example.com"])

    def test_password_mismatch(self) -> None:
        """Несовпадение паролей не создаёт пользователя."""
        response = self.client.post(
            reverse("users:register"),
            {"email": "new@example.com", "password1": "verysecret123", "password2": "other12345"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(email="new@example.com").exists())

    def test_duplicate_email(self) -> None:
        """Повторная регистрация с той же почтой невозможна."""
        User.objects.create_user(username="dup@example.com", email="dup@example.com", password="secret12345")

        response = self.client.post(
            reverse("users:register"),
            {"email": "dup@example.com", "password1": "verysecret123", "password2": "verysecret123"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "уже зарегистрирован")
        self.assertEqual(User.objects.filter(email="dup@example.com").count(), 1)


class LoginTests(TestCase):
    """Проверки входа по email и паролю."""

    def setUp(self) -> None:
        """Создать пользователя."""
        self.user = User.objects.create_user(
            username="login@example.com",
            email="login@example.com",
            password="secret12345",
        )

    def test_login_by_email(self) -> None:
        """Вход по паре email и пароль проходит успешно."""
        response = self.client.post(
            reverse("users:login"),
            {"username": "login@example.com", "password": "secret12345"},
        )

        self.assertRedirects(response, "/")
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_wrong_password(self) -> None:
        """Неверный пароль показывает ошибку и не авторизует."""
        response = self.client.post(
            reverse("users:login"),
            {"username": "login@example.com", "password": "wrong-password"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Неверная почта или пароль")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout(self) -> None:
        """Выход завершает сессию и ведёт на главную."""
        self.client.force_login(self.user)

        response = self.client.post(reverse("users:logout"))

        self.assertRedirects(response, "/")
        self.assertNotIn("_auth_user_id", self.client.session)


class ProductAccessTests(TestCase):
    """Проверки доступа к страницам управления товарами."""

    def setUp(self) -> None:
        """Создать категорию и товар."""
        self.category = Category.objects.create(name="Смартфоны", description="Телефоны")
        self.product = Product.objects.create(
            name="Galaxy S25",
            description="Флагманский смартфон",
            category=self.category,
            price="79999.00",
        )

    def test_product_list_is_public(self) -> None:
        """Список товаров доступен без авторизации."""
        response = self.client.get(reverse("catalog:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Galaxy S25")

    def test_detail_requires_login(self) -> None:
        """Страница товара требует авторизации."""
        response = self.client.get(f"/products/{self.product.pk}/")

        self.assertRedirects(response, f"/users/login/?next=/products/{self.product.pk}/")

    def test_create_requires_login(self) -> None:
        """Создание товара требует авторизации."""
        response = self.client.get(reverse("catalog:product_create"))

        self.assertRedirects(response, "/users/login/?next=/products/create/")

    def test_update_requires_login(self) -> None:
        """Редактирование товара требует авторизации."""
        response = self.client.get(reverse("catalog:product_update", args=[self.product.pk]))

        self.assertRedirects(response, f"/users/login/?next=/products/{self.product.pk}/edit/")

    def test_delete_requires_login(self) -> None:
        """Удаление товара требует авторизации."""
        response = self.client.get(reverse("catalog:product_delete", args=[self.product.pk]))

        self.assertRedirects(response, f"/users/login/?next=/products/{self.product.pk}/delete/")

    def test_authorized_user_has_access(self) -> None:
        """Авторизованный пользователь открывает управление своими товарами."""
        user = User.objects.create_user(username="buyer@example.com", email="buyer@example.com", password="secret12345")
        self.product.owner = user
        self.product.save(update_fields=["owner"])
        self.client.force_login(user)

        for url in (
            f"/products/{self.product.pk}/",
            reverse("catalog:product_create"),
            reverse("catalog:product_update", args=[self.product.pk]),
            reverse("catalog:product_delete", args=[self.product.pk]),
        ):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, url)
