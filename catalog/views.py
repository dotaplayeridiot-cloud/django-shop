"""Контроллеры приложения catalog."""

from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from catalog.forms import ProductForm
from catalog.models import Product


def home(request: HttpRequest) -> HttpResponse:
    """Показать главную страницу со списком товаров."""
    products = Product.objects.all()
    return render(request, "catalog/home.html", {"products": products})


def contacts(request: HttpRequest) -> HttpResponse:
    """Показать страницу с контактной информацией."""
    return render(request, "catalog/contacts.html")


def product_detail(request: HttpRequest, pk: int) -> HttpResponse:
    """Показать подробную информацию о товаре по его pk."""
    product = get_object_or_404(Product, pk=pk)
    return render(request, "catalog/product_detail.html", {"product": product})


def product_create(request: HttpRequest) -> HttpResponse:
    """Показать и обработать форму создания товара."""
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"Товар «{product.name}» добавлен")
            return redirect("catalog:product_detail", pk=product.pk)
    else:
        form = ProductForm()

    return render(request, "catalog/product_form.html", {"form": form})
