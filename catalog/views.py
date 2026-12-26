"""Контроллеры приложения catalog на CBV."""

from typing import Any

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from catalog.forms import ProductForm
from catalog.models import Product


class ProductOwnerOrModeratorMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Доступ к изменению продукта: владелец или модератор."""

    def test_func(self) -> bool:
        """Проверить, что пользователь владелец продукта или модератор."""
        product = self.get_object()
        user = self.request.user
        return (
            product.owner_id == user.pk
            or user.has_perm("catalog.can_unpublish_product")
            or user.has_perm("catalog.delete_product")
        )


class ProductListView(ListView):
    """Главная страница со списком товаров, доступна всем."""

    model = Product
    template_name = "catalog/home.html"
    context_object_name = "products"


class ContactsView(TemplateView):
    """Страница с контактной информацией."""

    template_name = "catalog/contacts.html"


class ProductDetailView(LoginRequiredMixin, DetailView):
    """Подробная информация о товаре — только для авторизованных."""

    model = Product
    template_name = "catalog/product_detail.html"
    context_object_name = "product"


class ProductCreateView(LoginRequiredMixin, CreateView):
    """Создание товара: владелец заполняется текущим пользователем."""

    model = Product
    form_class = ProductForm
    template_name = "catalog/product_form.html"

    def form_valid(self, form: ProductForm) -> HttpResponse:
        """Привязать товар к авторизованному пользователю."""
        form.instance.owner = self.request.user
        return super().form_valid(form)

    def get_success_url(self) -> str:
        """После сохранения открыть страницу созданного товара."""
        return reverse("catalog:product_detail", kwargs={"pk": self.object.pk})


class ProductUpdateView(ProductOwnerOrModeratorMixin, UpdateView):
    """Редактирование товара владельцем или модератором."""

    model = Product
    form_class = ProductForm
    template_name = "catalog/product_form.html"

    def get_success_url(self) -> str:
        """После сохранения открыть страницу отредактированного товара."""
        return reverse("catalog:product_detail", kwargs={"pk": self.object.pk})


class ProductDeleteView(ProductOwnerOrModeratorMixin, DeleteView):
    """Удаление товара владельцем или модератором."""

    model = Product
    template_name = "catalog/product_confirm_delete.html"
    success_url = reverse_lazy("catalog:home")


class ProductUnpublishView(LoginRequiredMixin, PermissionRequiredMixin, View):
    """Отмена публикации товара модератором."""

    permission_required = "catalog.can_unpublish_product"
    raise_exception = True

    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        """Снять товар с публикации."""
        product = get_object_or_404(Product, pk=pk)
        product.is_published = False
        product.save(update_fields=["is_published"])
        messages.success(request, f"Товар «{product.name}» снят с публикации")
        return redirect("catalog:product_detail", pk=product.pk)


class ProductPublishView(LoginRequiredMixin, PermissionRequiredMixin, View):
    """Публикация товара модератором."""

    permission_required = "catalog.can_unpublish_product"
    raise_exception = True

    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        """Опубликовать товар."""
        product = get_object_or_404(Product, pk=pk)
        product.is_published = True
        product.save(update_fields=["is_published"])
        messages.success(request, f"Товар «{product.name}» опубликован")
        return redirect("catalog:product_detail", pk=product.pk)
