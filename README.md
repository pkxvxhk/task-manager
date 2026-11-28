# Трекер завдань

Навчальний проєкт на Django для роботи із завданнями. У ньому є модель `Task`, керування завданнями через адмін-панель і перші class-based views: список, сторінка завдання та форма створення.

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

Після запуску відкрийте `http://127.0.0.1:8000/`. Список завдань доступний за адресою `/`, форма створення — `/tasks/new/`, сторінка завдання — `/tasks/<id>/`, адмін-панель — `/admin/`.

Для локальної роботи використовується SQLite. Перед розгортанням задайте власний `SECRET_KEY`, вимкніть `DEBUG` і налаштуйте `ALLOWED_HOSTS` та PostgreSQL.
