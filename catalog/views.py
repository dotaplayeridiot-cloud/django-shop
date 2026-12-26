"""Контроллеры приложения catalog."""

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


def home(request: HttpRequest) -> HttpResponse:
    """Показать главную страницу интернет-магазина."""
    return render(request, "catalog/home.html")


def contacts(request: HttpRequest) -> HttpResponse:
    """Показать страницу с контактной информацией."""
    return render(request, "catalog/contacts.html")
