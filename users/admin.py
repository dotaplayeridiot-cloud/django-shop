"""Админка пользователей."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from users.models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Админка пользователя с дополнительными полями."""

    model = User
    list_display = ("id", "email", "phone", "country", "is_staff")
    search_fields = ("email", "phone", "country")
    ordering = ("email",)

    fieldsets = UserAdmin.fieldsets + (
        ("Дополнительно", {"fields": ("avatar", "phone", "country")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Дополнительно", {"fields": ("email", "avatar", "phone", "country")}),
    )
