# SkyShop

Учебный интернет-магазин на Django. Проект развивается домашними заданиями
курса SkyPro: на каждом уроке добавляется новая функциональность.

## Возможности

- Главная страница магазина с карточками популярных товаров.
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
│   │   ├── home.html
│   │   └── contacts.html
│   ├── admin.py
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

- `http://127.0.0.1:8000/` — главная (также доступна по `/home/`);
- `http://127.0.0.1:8000/contacts/` — контакты;
- `http://127.0.0.1:8000/admin/` — админка Django.

## Модели

`Category`: наименование, описание.

`Product`: наименование, описание, изображение (`ImageField`), категория
(`ForeignKey` на `Category`), цена, дата создания (`created_at`) и дата
последнего изменения (`updated_at`). У моделей заданы `Meta.verbose_name`,
`Meta.verbose_name_plural` и метод `__str__`.

Изображения товаров сохраняются в `media/` (`MEDIA_URL = /media/`,
`MEDIA_ROOT = BASE_DIR / media`), в режиме отладки отдаются через `static()`.

## Админка

- `Category`: в списке `id` и `name`.
- `Product`: в списке `id`, `name`, `price`, `category`; фильтр по категории;
  поиск по `name` и `description`.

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
