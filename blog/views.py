"""Контроллеры блога на CBV."""

from typing import Optional

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import F, QuerySet
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from blog.forms import BlogPostForm
from blog.models import BlogPost

CONTENT_MANAGER_GROUP = "Контент-менеджер"


class ContentManagerMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Доступ к управлению блогом только для контент-менеджеров."""

    def test_func(self) -> bool:
        """Проверить, что пользователь входит в группу контент-менеджеров."""
        user = self.request.user
        return user.is_superuser or user.groups.filter(name=CONTENT_MANAGER_GROUP).exists()


class BlogPostListView(ListView):
    """Список опубликованных статей блога."""

    model = BlogPost
    template_name = "blog/post_list.html"
    context_object_name = "posts"

    def get_queryset(self) -> QuerySet[BlogPost]:
        """Показать только статьи с положительным признаком публикации."""
        return BlogPost.objects.filter(is_published=True)


class BlogPostDetailView(DetailView):
    """Страница статьи с увеличением счётчика просмотров."""

    model = BlogPost
    template_name = "blog/post_detail.html"
    context_object_name = "post"

    def get_object(self, queryset: Optional[QuerySet[BlogPost]] = None) -> BlogPost:
        """Вернуть статью и увеличить количество её просмотров на единицу."""
        post = super().get_object(queryset)
        BlogPost.objects.filter(pk=post.pk).update(views_count=F("views_count") + 1)
        post.refresh_from_db(fields=["views_count"])
        return post


class BlogPostCreateView(ContentManagerMixin, CreateView):
    """Создание статьи блога контент-менеджером."""

    model = BlogPost
    form_class = BlogPostForm
    template_name = "blog/post_form.html"

    def get_success_url(self) -> str:
        """После создания открыть страницу новой статьи."""
        return reverse("blog:post_detail", kwargs={"pk": self.object.pk})


class BlogPostUpdateView(ContentManagerMixin, UpdateView):
    """Редактирование статьи блога контент-менеджером."""

    model = BlogPost
    form_class = BlogPostForm
    template_name = "blog/post_form.html"

    def get_success_url(self) -> str:
        """После редактирования открыть страницу отредактированной статьи."""
        return reverse("blog:post_detail", kwargs={"pk": self.object.pk})


class BlogPostDeleteView(ContentManagerMixin, DeleteView):
    """Удаление статьи блога контент-менеджером."""

    model = BlogPost
    template_name = "blog/post_confirm_delete.html"
    success_url = reverse_lazy("blog:post_list")
