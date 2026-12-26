"""Контроллеры регистрации и авторизации."""

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.core.mail import send_mail
from django.http import HttpRequest, HttpResponse
from django.urls import reverse_lazy
from django.views.generic import CreateView

from users.forms import LoginForm, RegistrationForm


class RegisterView(CreateView):
    """Регистрация пользователя с отправкой приветственного письма."""

    form_class = RegistrationForm
    template_name = "users/register.html"
    success_url = reverse_lazy("users:login")

    def form_valid(self, form: RegistrationForm) -> HttpResponse:
        """Создать пользователя, отправить письмо и перейти ко входу."""
        response = super().form_valid(form)
        user = self.object

        send_mail(
            subject="Добро пожаловать в SkyShop!",
            message=(
                f"Здравствуйте, {user.email}!\n\n"
                "Спасибо за регистрацию в интернет-магазине SkyShop.\n"
                "Теперь вы можете управлять товарами в личном кабинете."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )

        messages.success(self.request, "Регистрация прошла успешно. Проверьте почту и войдите.")
        return response


class UserLoginView(LoginView):
    """Вход по электронной почте и паролю."""

    authentication_form = LoginForm
    template_name = "users/login.html"
    redirect_authenticated_user = True
