"""Формы регистрации и авторизации пользователей."""

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from users.models import User

INPUT_CLASS = "form-control"


class RegistrationForm(UserCreationForm):
    """Форма регистрации с подтверждением пароля и дополнительными полями."""

    password1 = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={"class": INPUT_CLASS, "autocomplete": "new-password"}),
        help_text="Минимум 8 символов, не только цифры.",
    )
    password2 = forms.CharField(
        label="Подтверждение пароля",
        widget=forms.PasswordInput(attrs={"class": INPUT_CLASS, "autocomplete": "new-password"}),
        help_text="Введите пароль ещё раз.",
    )

    class Meta:
        """Поля формы и виджеты."""

        model = User
        fields = ("email", "avatar", "phone", "country")
        widgets = {
            "email": forms.EmailInput(attrs={"class": INPUT_CLASS, "autocomplete": "email"}),
            "avatar": forms.ClearableFileInput(attrs={"class": INPUT_CLASS, "accept": "image/*"}),
            "phone": forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "+7 900 000-00-00"}),
            "country": forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "Россия"}),
        }

    def __init__(self, *args: object, **kwargs: object) -> None:
        """Сделать почту обязательной и задать стили полям."""
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True
        self.fields["avatar"].required = False
        self.fields["phone"].required = False
        self.fields["country"].required = False

    def clean_email(self) -> str:
        """Привести почту к нижнему регистру и проверить уникальность."""
        email = str(self.cleaned_data["email"]).strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Пользователь с такой почтой уже зарегистрирован")
        return email

    def save(self, commit: bool = True) -> User:
        """Сохранить пользователя, подставив email в username."""
        user = super().save(commit=False)
        user.username = user.email
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    """Форма входа по электронной почте и паролю."""

    username = forms.EmailField(
        label="Электронная почта",
        widget=forms.EmailInput(attrs={"class": INPUT_CLASS, "autocomplete": "email"}),
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={"class": INPUT_CLASS, "autocomplete": "current-password"}),
    )
