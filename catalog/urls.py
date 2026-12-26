"""Маршруты приложения catalog."""

from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.home, name="home"),
    path("home/", views.home, name="home_page"),
    path("contacts/", views.contacts, name="contacts"),
]
