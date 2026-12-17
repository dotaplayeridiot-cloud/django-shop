"""Тесты страниц приложения catalog."""

from django.test import TestCase
from django.urls import reverse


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
