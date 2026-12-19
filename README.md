# Task Manager

Вебзастосунок для особистого планування завдань і спільної роботи над ними. Інтерфейс побудований на Bootstrap 5, backend — Django.

## Можливості

- Реєстрація, вхід і вихід користувачів.
- Створення, перегляд, редагування та видалення завдань із назвою, описом, статусом, пріоритетом і терміном виконання.
- Фільтрація за статусом, пріоритетом і діапазоном дат; список із пагінацією.
- Запрошення зареєстрованих користувачів як учасників завдання та обговорення через коментарі.
- Завдання приватні за замовчуванням. Переглядати їх можуть власник і додані учасники; змінювати та видаляти — лише власник.
- Адмін-панель Django для керування завданнями й коментарями.
- Перемикання темної та світлої блакитної теми. Вибір зберігається в браузері.
- Медіавкладення до завдань із переглядом і завантаженням. Підтримуються JPG, PNG, GIF, WebP, MP4, WebM, MP3, WAV та OGG. До 5 файлів на завдання, до 25 МБ кожен.
- Вкладення доступні власнику й учасникам завдання. Додавати та видаляти їх може власник.
- SQLite для локальної роботи; PostgreSQL налаштовується змінними середовища.

## Локальний запуск

Потрібен Python 3.12 або новіший.

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Відкрийте http://127.0.0.1:8000/. Для зупинки сервера натисніть `Ctrl+C` у вікні PowerShell. Файли зберігаються в `private_media` поруч із базою даних. Для резервного копіювання збережіть обидва.

## Запуск на Windows без встановлення Python

Щоб створити portable-версію з `.exe`, на комп'ютері для збірки потрібен Python 3.12+ і виконати:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
./build_windows.ps1
```

Скрипт створить `dist/TaskManager-Windows.zip`. Перенесіть ZIP на інший Windows-комп'ютер, розпакуйте повністю та запустіть `TaskManager.exe`. Окремо встановлювати Python або Django там не потрібно. При першому запуску застосунок сам застосує міграції, відкриє сторінку в браузері та дозволить зареєструвати користувача. Для створення адміністратора запустіть `TaskManager.exe --createsuperuser` із PowerShell у розпакованій папці та дотримуйтесь підказок у вікні. Потім відкрийте `http://127.0.0.1:<порт>/admin/`; порт показується при звичайному запуску застосунку. Консольне вікно має залишатися відкритим; `Ctrl+C` зупиняє програму. База даних, вкладення та секрет зберігаються у `%LOCALAPPDATA%\TaskManager` окремо на кожному комп'ютері.

## PostgreSQL і production

Встановіть PostgreSQL та задайте змінні середовища перед запуском:

```powershell
$env:DB_ENGINE = "postgresql"
$env:POSTGRES_DB = "task_manager"
$env:POSTGRES_USER = "postgres"
$env:POSTGRES_PASSWORD = "your-password"
$env:POSTGRES_HOST = "localhost"
$env:POSTGRES_PORT = "5432"
$env:DJANGO_SECRET_KEY = "generate-a-long-random-secret"
$env:DJANGO_DEBUG = "0"
$env:DJANGO_ALLOWED_HOSTS = "your-domain.example"
python manage.py migrate
```

За `DJANGO_DEBUG=0` активуються secure cookies і HTTPS redirect (його можна вимкнути лише якщо TLS завершується на проксі: `DJANGO_SECURE_SSL_REDIRECT=0`). Production секретний ключ обов'язковий. Перед відкриттям застосунку в інтернеті налаштуйте HTTPS і `ALLOWED_HOSTS` для свого домену.

## Перевірки

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test tasks
```
