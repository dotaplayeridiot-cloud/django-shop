"""Кастомная команда создания групп с правами."""

from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand

MODERATOR_GROUP = "Модератор продуктов"
CONTENT_MANAGER_GROUP = "Контент-менеджер"

MODERATOR_PERMISSIONS = ("can_unpublish_product", "delete_product")
CONTENT_MANAGER_PERMISSIONS = (
    "add_blogpost",
    "change_blogpost",
    "delete_blogpost",
    "view_blogpost",
)


class Command(BaseCommand):
    """Создаёт группы «Модератор продуктов» и «Контент-менеджер» с правами."""

    help = "Создаёт группы модераторов и контент-менеджеров и назначает им права"

    def handle(self, *args: object, **options: object) -> None:
        """Создать группы и назначить им права из каталога и блога."""
        catalog_type = ContentType.objects.get(app_label="catalog", model="product")
        blog_type = ContentType.objects.get(app_label="blog", model="blogpost")

        moderator, _ = Group.objects.get_or_create(name=MODERATOR_GROUP)
        moderator.permissions.set(
            Permission.objects.filter(
                content_type=catalog_type,
                codename__in=MODERATOR_PERMISSIONS,
            )
        )

        content_manager, _ = Group.objects.get_or_create(name=CONTENT_MANAGER_GROUP)
        content_manager.permissions.set(
            Permission.objects.filter(
                content_type=blog_type,
                codename__in=CONTENT_MANAGER_PERMISSIONS,
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Группа «{MODERATOR_GROUP}»: {moderator.permissions.count()} прав; "
                f"группа «{CONTENT_MANAGER_GROUP}»: {content_manager.permissions.count()} прав"
            )
        )
