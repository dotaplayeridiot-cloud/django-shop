"""Модели каталога: категории и продукты."""

from django.conf import settings
from django.db import models


class Category(models.Model):
    """Категория товаров."""

    name = models.CharField(max_length=100, verbose_name="наименование")
    description = models.TextField(blank=True, verbose_name="описание")

    class Meta:
        """Настройки отображения категории."""

        verbose_name = "категория"
        verbose_name_plural = "категории"
        ordering = ["name"]

    def __str__(self) -> str:
        """Вернуть название категории."""
        return self.name


class Product(models.Model):
    """Товар интернет-магазина."""

    name = models.CharField(max_length=200, verbose_name="наименование")
    description = models.TextField(blank=True, verbose_name="описание")
    image = models.ImageField(upload_to="products/", blank=True, null=True, verbose_name="изображение")
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="products",
        verbose_name="категория",
    )
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="цена за покупку")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="products",
        null=True,
        blank=True,
        verbose_name="владелец",
    )
    is_published = models.BooleanField(default=False, verbose_name="опубликован")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="дата последнего изменения")

    class Meta:
        """Настройки отображения продукта."""

        verbose_name = "продукт"
        verbose_name_plural = "продукты"
        ordering = ["name"]
        permissions = [
            ("can_unpublish_product", "Может отменять публикацию продукта"),
        ]

    def __str__(self) -> str:
        """Вернуть название продукта."""
        return self.name
