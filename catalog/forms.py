"""Формы каталога."""

from django import forms

from catalog.models import Product


class ProductForm(forms.ModelForm):
    """Форма создания товара с обязательными полями и проверкой цены."""

    class Meta:
        """Поля формы и подписи."""

        model = Product
        fields = ["name", "description", "image", "category", "price"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "price": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0.01"}),
        }

    def __init__(self, *args: object, **kwargs: object) -> None:
        """Сделать описание обязательным и подписать поле изображения."""
        super().__init__(*args, **kwargs)
        self.fields["description"].required = True
        self.fields["image"].widget = forms.ClearableFileInput(attrs={"class": "form-control"})
        self.fields["image"].required = False

    def clean_name(self) -> str:
        """Проверить, что название не короче двух символов."""
        name = str(self.cleaned_data["name"]).strip()
        if len(name) < 2:
            raise forms.ValidationError("Название должно содержать хотя бы 2 символа")
        return name

    def clean_description(self) -> str:
        """Проверить, что описание не пустое."""
        description = str(self.cleaned_data["description"]).strip()
        if not description:
            raise forms.ValidationError("Описание не может быть пустым")
        return description

    def clean_price(self) -> float:
        """Проверить, что цена положительная."""
        price = self.cleaned_data["price"]
        if price is None or price <= 0:
            raise forms.ValidationError("Цена должна быть больше нуля")
        return price
