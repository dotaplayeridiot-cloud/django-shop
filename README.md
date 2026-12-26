# SkyShop

Учебный интернет-магазин на Django. Проект развивается домашними заданиями
курса SkyPro: на каждом уроке добавляется новая функциональность.

## Возможности

- Главная страница магазина с карточками популярных товаров.
- Страница контактов с телефонами, почтой, адресом и реквизитами.
- Вёрстка на Bootstrap 5 (подключается по CDN).
- Маршрутизация вынесена в приложение `catalog` и подключена через `include`.

## Структура

```
├── manage.py
├── config              # настройки проекта
│   ├── settings.py
│   ├── urls.py         # admin + include("catalog.urls")
│   ├── asgi.py
│   └── wsgi.py
├── catalog             # основное приложение
│   ├── templates/catalog
│   │   ├── home.html
│   │   └── contacts.html
│   ├── tests.py        # тесты страниц
│   ├── urls.py
│   └── views.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Установка

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Запуск

```bash
python manage.py migrate
python manage.py runserver
```

Страницы:

- `http://127.0.0.1:8000/` — главная (также доступна по `/home/`);
- `http://127.0.0.1:8000/contacts/` — контакты;
- `http://127.0.0.1:8000/admin/` — админка Django.

Все адреса заканчиваются на `/`.

## Проверки

```bash
python manage.py check
python manage.py test
```

Тесты проверяют коды ответов, используемые шаблоны и редирект адресов без слэша.

## GitFlow

- `main` — стабильная версия;
- `develop` — ветка разработки;
- `feature/homework_1` — ветка домашней работы, из неё создаётся pull request в `develop`.
