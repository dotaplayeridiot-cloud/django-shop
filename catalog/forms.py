"""Формы каталога: валидация запрещённых слов, цены и стилизация полей."""

from django import forms

from catalog.models import Product

FORBIDDEN_WORDS: tuple[str, ...] = (
    "казино",
    "криптовалюта",
    "крипта",
    "биржа",
    "дешево",
    "бесплатно",
    "обман",
    "полиция",
    "радар",
)

FIELD_STYLES: dict[str, str] = {
    "name": "form-control",
    "description": "form-control",
    "image": "form-control",
    "category": "form-select",
    "price": "form-control",
}


class ProductForm(forms.ModelForm):
    """Форма создания и редактирования товара.

    Проверяет отсутствие запрещённых слов в названии и описании,
    положительное значение цены и оформляет все поля в стиле Bootstrap.
    """

    class Meta:
        """Поля формы и базовые виджеты."""

        model = Product
        fields = ["name", "description", "image", "category", "price"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args: object, **kwargs: object) -> None:
        """Настроить обязательность полей и стили всех виджетов."""
        super().__init__(*args, **kwargs)
        self.fields["description"].required = True
        self.fields["image"].required = False

        for field_name, css_class in FIELD_STYLES.items():
            self.fields[field_name].widget.attrs["class"] = css_class

        self.fields["price"].widget.attrs.update({"step": "0.01", "min": "0.01"})
        self.fields["image"].widget.attrs["accept"] = "image/*"

    def _check_forbidden_words(self, value: str, field_label: str) -> str:
        """Проверить текст на запрещённые слова без учёта регистра."""
        lowered = value.lower()
        found = [word for word in FORBIDDEN_WORDS if word in lowered]
        if found:
            raise forms.ValidationError(
                f"Поле «{field_label}» содержит запрещённые слова: {', '.join(found)}"
            )
        return value

    def clean_name(self) -> str:
        """Проверить название: длина и отсутствие запрещённых слов."""
        name = str(self.cleaned_data["name"]).strip()
        if len(name) < 2:
            raise forms.ValidationError("Название должно содержать хотя бы 2 символа")
        return self._check_forbidden_words(name, "Наименование")

    def clean_description(self) -> str:
        """Проверить описание: непустое и без запрещённых слов."""
        description = str(self.cleaned_data["description"]).strip()
        if not description:
            raise forms.ValidationError("Описание не может быть пустым")
        return self._check_forbidden_words(description, "Описание")

    def clean_price(self) -> float:
        """Проверить, что цена положительная."""
        price = self.cleaned_data["price"]
        if price is None or price <= 0:
            raise forms.ValidationError("Цена не может быть отрицательной или равной нулю")
        return price
