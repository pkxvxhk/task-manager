# Трекер завдань

Навчальний Django-проєкт: модель завдання, реєстрація в адмін-панелі та перші class-based views — список, деталі й форма створення.

## Локальний запуск у Windows

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py makemigrations tasks
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Сторінки: `/` — список, `/tasks/new/` — створення, `/tasks/<id>/` — деталі, `/admin/` — адмін-панель.

Для першого локального етапу використовується SQLite. Перед розгортанням замініть `SECRET_KEY`, вимкніть `DEBUG` і налаштуйте `ALLOWED_HOSTS` та PostgreSQL.
