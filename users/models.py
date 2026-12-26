"""Модель пользователя с авторизацией по электронной почте."""

from typing import Any

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Пользователь интернет-магазина.

    Авторизация выполняется по email, поле username заполняется автоматически.
    """

    username = models.CharField(max_length=254, unique=True, blank=True, verbose_name="имя пользователя")
    email = models.EmailField(unique=True, verbose_name="электронная почта")
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True, verbose_name="аватар")
    phone = models.CharField(max_length=20, blank=True, verbose_name="номер телефона")
    country = models.CharField(max_length=100, blank=True, verbose_name="страна")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    class Meta:
        """Настройки отображения пользователя."""

        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"

    def save(self, *args: Any, **kwargs: Any) -> None:
        """Заполнить username адресом почты, если он не задан."""
        if not self.username:
            self.username = self.email
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        """Вернуть электронную почту пользователя."""
        return self.email
