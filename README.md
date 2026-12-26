# SkyShop

Учебный интернет-магазин на Django. Проект развивается домашними заданиями
курса SkyPro: на каждом уроке добавляется новая функциональность.

## Возможности

- Главная страница со списком товаров (цикл по `Product.objects.all()`,
  описание обрезается до 100 символов).
- Страница товара `/products/<pk>/` со всей информацией и переходом назад.
- Форма добавления товара с валидацией и сохранением в базу.
- Общий шаблон `base.html` (хедер, подвал, стили) и подшаблон меню
  `includes/navbar.html`.
- Блог: статьи с превью, полный CRUD на CBV, счётчик просмотров и фильтр
  опубликованных записей.
- Регистрация и вход по электронной почте, приветственное письмо после
  регистрации.
- Управление товарами доступно только авторизованным пользователям, список
  товаров — всем.
- Все контроллеры каталога и блога реализованы на CBV.
- Страница контактов с телефонами, почтой, адресом и реквизитами.
- Вёрстка на Bootstrap 5 (подключается по CDN).
- Модели `Category` и `Product`, подключённые к PostgreSQL.
- Админка с настроенным отображением, фильтром и поиском.
- Фикстуры и кастомная команда для быстрой загрузки тестовых данных.

## Структура

```
├── manage.py
├── config              # настройки проекта
│   ├── settings.py     # PostgreSQL из .env, MEDIA_URL/MEDIA_ROOT
│   └── urls.py         # admin + include("catalog.urls") + media в DEBUG
├── catalog             # основное приложение
│   ├── fixtures
│   │   ├── categories.json
│   │   └── products.json
│   ├── management/commands/load_test_data.py
│   ├── migrations/0001_initial.py
│   ├── templates/catalog
│   │   ├── base.html
│   │   ├── includes/navbar.html
│   │   ├── home.html
│   │   ├── product_detail.html
│   │   ├── product_form.html
│   │   └── contacts.html
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── blog                # приложение блога
│   ├── migrations/0001_initial.py
│   ├── templates/blog
│   │   ├── post_list.html
│   │   ├── post_detail.html
│   │   ├── post_form.html
│   │   └── post_confirm_delete.html
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── users               # приложение пользователей
│   ├── migrations/0001_initial.py
│   ├── templates/users
│   │   ├── register.html
│   │   └── login.html
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── screenshots         # скриншоты работы в Django shell
├── .env.example        # шаблон переменных окружения
├── requirements.txt
└── README.md
```

## Установка

1. Создайте базу данных PostgreSQL (например, `django_shop`).
2. Установите зависимости и заполните `.env`:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Переменные окружения: `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`.
Файл `.env` в репозиторий не попадает.

## Запуск

```bash
python manage.py migrate
python manage.py runserver
```

Страницы:

- `http://127.0.0.1:8000/` — главная со списком товаров (также доступна по `/home/`);
- `http://127.0.0.1:8000/products/<pk>/` — страница товара;
- `http://127.0.0.1:8000/products/create/` — добавление товара;
- `http://127.0.0.1:8000/products/<pk>/edit/` — редактирование товара;
- `http://127.0.0.1:8000/products/<pk>/delete/` — удаление товара;
- `http://127.0.0.1:8000/contacts/` — контакты;
- `http://127.0.0.1:8000/users/register/` — регистрация;
- `http://127.0.0.1:8000/users/login/` — вход по почте и паролю;
- `http://127.0.0.1:8000/blogs/` — список статей блога;
- `http://127.0.0.1:8000/blogs/<pk>/` — статья;
- `http://127.0.0.1:8000/blogs/create/` — новая статья;
- `http://127.0.0.1:8000/admin/` — админка Django.

## Модели

`Category`: наименование, описание.

`Product`: наименование, описание, изображение (`ImageField`), категория
(`ForeignKey` на `Category`), цена, дата создания (`created_at`) и дата
последнего изменения (`updated_at`). У моделей заданы `Meta.verbose_name`,
`Meta.verbose_name_plural` и метод `__str__`.

Изображения товаров сохраняются в `media/` (`MEDIA_URL = /media/`,
`MEDIA_ROOT = BASE_DIR / media`), в режиме отладки отдаются через `static()`.

## Страницы и шаблоны

- `base.html` — общий каркас: заголовок, меню, сообщения, контент, подвал.
  Все страницы наследуются от него через `{% extends %}`.
- `includes/navbar.html` — подшаблон меню, подключается в `base.html` через
  `{% include %}` и подсвечивает активный пункт.
- `home.html` — список товаров циклом `{% for product in products %}`:
  изображение, название и описание, обрезанное фильтром `truncatechars:100`,
  ссылка «Подробнее» на страницу товара.
- `product_detail.html` — полная информация о товаре (название, описание,
  изображение, цена, категория, даты) и кнопка возврата на главную.
- `product_form.html` — форма создания товара с `{% csrf_token %}`,
  обязательными полями и выводом ошибок.

## Форма создания товара

`ProductForm` (ModelForm) принимает название, описание, изображение, категорию
и цену. Название и описание обязательны, цена должна быть больше нуля —
при ошибках форма возвращается с сообщениями, при успехе товар сохраняется
в базу и открывается его страница.

Форма используется и при редактировании товара, поэтому CRUD полностью
покрыт: список, страница товара, создание, редактирование и удаление.

### Запрещённые слова

Список запрещённых слов вынесен в константу `FORBIDDEN_WORDS`
(`catalog/forms.py`): казино, криптовалюта, крипта, биржа, дешево, бесплатно,
обман, полиция, радар. Название и описание проверяются без учёта регистра,
при совпадении выводится сообщение с найденными словами.

### Валидация цены

`clean_price` не пропускает отрицательные и нулевые значения с сообщением
«Цена не может быть отрицательной или равной нулю».

### Стилизация

В `__init__` формы всем полям назначаются классы Bootstrap (`form-control`,
`form-select`), чекбоксы отображаются через `form-check-input`.


- `Category`: в списке `id` и `name`.
- `Product`: в списке `id`, `name`, `price`, `category`; фильтр по категории;
  поиск по `name` и `description`.

## Блог

Приложение `blog` содержит модель `BlogPost`: заголовок, содержимое, превью,
дата создания, признак публикации и количество просмотров. Для записей
реализован полный CRUD на CBV:

- `BlogPostListView` — список статей, `get_queryset` оставляет только
  опубликованные;
- `BlogPostDetailView` — статья, `get_object` увеличивает счётчик просмотров;
- `BlogPostCreateView` — создание статьи;
- `BlogPostUpdateView` — редактирование, после сохранения редирект на статью;
- `BlogPostDeleteView` — удаление с подтверждением.

Шаблоны блога наследуют `catalog/base.html` и используют общее меню
`includes/navbar.html`. Маршруты подключены по префиксу `blogs/`.

## Пользователи и доступ

Модель `users.User` наследуется от `AbstractUser`, `USERNAME_FIELD = "email"`,
дополнительно хранит аватар, телефон и страну. `username` заполняется адресом
почты автоматически.

- `/users/register/` — регистрация: почта, пароль и подтверждение пароля,
  дополнительные поля; после создания отправляется приветственное письмо
  (в разработке письма выводятся в консоль).
- `/users/login/` — вход по паре email и пароль, при ошибке показывается
  сообщение.
- `/users/logout/` — выход (POST).

Страницы управления товарами (`/products/<pk>/`, создание, редактирование,
удаление) закрыты `LoginRequiredMixin`, анонимный пользователь перенаправляется
на страницу входа. Список товаров на главной доступен всем.

## Django shell

Примеры запросов (скриншоты — в папке `screenshots/`):

```python
from catalog.models import Category, Product

Category.objects.create(name="Смартфоны", description="Мобильные телефоны")
Product.objects.create(name="Galaxy S25", category=phone, price=79999)

Category.objects.all()
Product.objects.all()
Product.objects.filter(category__name="Смартфоны")
product.price = 69999
product.save()
Product.objects.filter(name="AirPods Pro").delete()
```

## Фикстуры и команда загрузки

Фикстуры `catalog/fixtures/categories.json` и `products.json` можно применить
стандартной командой:

```bash
python manage.py loaddata categories
python manage.py loaddata products
```

Кастомная команда очищает таблицы и загружает фикстуры:

```bash
python manage.py load_test_data
```

Команда удаляет все продукты и категории, затем последовательно применяет
`categories.json` и `products.json`, поэтому связи продуктов с категориями
восстанавливаются корректно.

## Проверки

```bash
python manage.py check
python manage.py test
```

Тесты проверяют страницы, модели (включая `__str__`, связи и даты), настройки
админки и работу команды `load_test_data`.
