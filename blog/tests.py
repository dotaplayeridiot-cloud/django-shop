"""Тесты приложения blog: CRUD, счётчик просмотров и фильтр публикаций."""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from blog.models import BlogPost

User = get_user_model()


class BlogPostModelTests(TestCase):
    """Проверки модели блоговой записи."""

    def test_str_and_meta(self) -> None:
        """Строковое представление — заголовок, заданы verbose_name."""
        post = BlogPost.objects.create(title="Первая статья", content="Текст")

        self.assertEqual(str(post), "Первая статья")
        self.assertEqual(BlogPost._meta.verbose_name, "блоговая запись")
        self.assertEqual(BlogPost._meta.verbose_name_plural, "блоговые записи")

    def test_defaults(self) -> None:
        """По умолчанию статья опубликована, просмотров ноль."""
        post = BlogPost.objects.create(title="Статья", content="Текст")

        self.assertTrue(post.is_published)
        self.assertEqual(post.views_count, 0)
        self.assertIsNotNone(post.created_at)


class BlogPostListTests(TestCase):
    """Проверки списка статей."""

    def setUp(self) -> None:
        """Создать опубликованную и скрытую статьи."""
        self.published = BlogPost.objects.create(title="Опубликованная", content="Текст", is_published=True)
        self.hidden = BlogPost.objects.create(title="Черновик", content="Текст", is_published=False)

    def test_list_shows_only_published(self) -> None:
        """В списке только статьи с положительным признаком публикации."""
        response = self.client.get(reverse("blog:post_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Опубликованная")
        self.assertNotContains(response, "Черновик")

    def test_list_uses_base_template(self) -> None:
        """Шаблон списка наследует базовый шаблон с меню."""
        response = self.client.get(reverse("blog:post_list"))

        template_names = [template.name for template in response.templates]
        self.assertIn("blog/post_list.html", template_names)
        self.assertIn("catalog/base.html", template_names)
        self.assertContains(response, "Блог")


class BlogPostDetailTests(TestCase):
    """Проверки страницы статьи."""

    def test_detail_increments_views(self) -> None:
        """Каждое открытие статьи увеличивает счётчик просмотров."""
        post = BlogPost.objects.create(title="Статья", content="Текст")

        self.client.get(reverse("blog:post_detail", args=[post.pk]))
        post.refresh_from_db()
        self.assertEqual(post.views_count, 1)

        self.client.get(reverse("blog:post_detail", args=[post.pk]))
        post.refresh_from_db()
        self.assertEqual(post.views_count, 2)

    def test_detail_shows_content(self) -> None:
        """Страница статьи показывает заголовок и содержимое."""
        post = BlogPost.objects.create(title="Статья", content="Полный текст статьи")

        response = self.client.get(reverse("blog:post_detail", args=[post.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Статья")
        self.assertContains(response, "Полный текст статьи")


class BlogPostCrudTests(TestCase):
    """Проверки создания, редактирования и удаления статей."""

    def setUp(self) -> None:
        """Создать контент-менеджера и авторизовать его."""
        call_command("create_groups")
        self.user = User.objects.create_user(
            username="content@example.com", email="content@example.com", password="secret12345"
        )
        self.user.groups.add(Group.objects.get(name="Контент-менеджер"))
        self.client.force_login(self.user)

    def test_create_post(self) -> None:
        """Создание статьи ведёт на страницу новой статьи."""
        response = self.client.post(
            reverse("blog:post_create"),
            {"title": "Новая статья", "content": "Содержимое", "is_published": "on"},
        )

        post = BlogPost.objects.get(title="Новая статья")
        self.assertRedirects(response, f"/blogs/{post.pk}/")

    def test_update_post_redirects_to_detail(self) -> None:
        """После редактирования открывается страница отредактированной статьи."""
        post = BlogPost.objects.create(title="Старая", content="Текст")

        response = self.client.post(
            reverse("blog:post_update", args=[post.pk]),
            {"title": "Обновлённая", "content": "Новый текст", "is_published": "on"},
        )

        post.refresh_from_db()
        self.assertRedirects(response, f"/blogs/{post.pk}/")
        self.assertEqual(post.title, "Обновлённая")

    def test_delete_post(self) -> None:
        """Удаление статьи возвращает к списку и убирает запись."""
        post = BlogPost.objects.create(title="Удаляемая", content="Текст")

        response = self.client.post(reverse("blog:post_delete", args=[post.pk]))

        self.assertRedirects(response, reverse("blog:post_list"))
        self.assertFalse(BlogPost.objects.filter(pk=post.pk).exists())

    def test_urls_use_blogs_prefix(self) -> None:
        """Все адреса блога начинаются с /blogs/ и заканчиваются слэшем."""
        post = BlogPost.objects.create(title="Статья", content="Текст")

        self.assertEqual(reverse("blog:post_list"), "/blogs/")
        self.assertEqual(reverse("blog:post_detail", args=[post.pk]), f"/blogs/{post.pk}/")
        self.assertEqual(reverse("blog:post_create"), "/blogs/create/")
        self.assertEqual(reverse("blog:post_update", args=[post.pk]), f"/blogs/{post.pk}/edit/")
        self.assertEqual(reverse("blog:post_delete", args=[post.pk]), f"/blogs/{post.pk}/delete/")


class BlogAccessTests(TestCase):
    """Проверки доступа к управлению блогом."""

    def setUp(self) -> None:
        """Создать группы и статьи."""
        call_command("create_groups")
        self.post = BlogPost.objects.create(title="Статья", content="Текст", is_published=True)

    def _user(self, email: str, group: str | None = None) -> object:
        """Создать пользователя, при необходимости добавить в группу."""
        user = User.objects.create_user(username=email, email=email, password="secret12345")
        if group:
            user.groups.add(Group.objects.get(name=group))
        return user

    def test_anonymous_cannot_create_post(self) -> None:
        """Анонимный пользователь не может создавать статьи."""
        response = self.client.get(reverse("blog:post_create"))

        self.assertEqual(response.status_code, 302)

    def test_regular_user_cannot_create_post(self) -> None:
        """Обычный пользователь получает 403."""
        self.client.force_login(self._user("regular@example.com"))

        response = self.client.get(reverse("blog:post_create"))

        self.assertEqual(response.status_code, 403)

    def test_product_moderator_cannot_manage_blog(self) -> None:
        """Модератор продуктов не имеет доступа к блогу."""
        self.client.force_login(self._user("moderator2@example.com", "Модератор продуктов"))

        response = self.client.get(reverse("blog:post_create"))

        self.assertEqual(response.status_code, 403)

    def test_content_manager_can_manage_blog(self) -> None:
        """Контент-менеджер открывает создание и редактирование статей."""
        self.client.force_login(self._user("manager@example.com", "Контент-менеджер"))

        for url in (
            reverse("blog:post_create"),
            reverse("blog:post_update", args=[self.post.pk]),
            reverse("blog:post_delete", args=[self.post.pk]),
        ):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, url)
