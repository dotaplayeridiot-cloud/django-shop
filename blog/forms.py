"""Форма блоговой записи."""

from django import forms

from blog.models import BlogPost


class BlogPostForm(forms.ModelForm):
    """Форма создания и редактирования статьи блога."""

    class Meta:
        """Поля формы и виджеты."""

        model = BlogPost
        fields = ["title", "content", "preview", "is_published"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "content": forms.Textarea(attrs={"class": "form-control", "rows": 8}),
            "preview": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "is_published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
