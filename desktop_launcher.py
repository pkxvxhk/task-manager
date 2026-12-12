"""Launch Task Manager as a small local Windows application."""
import os
import secrets
import socket
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path


def get_data_directory():
    base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    directory = base / "TaskManager"
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def configure_environment(data_directory):
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "task_tracker.settings")
    os.environ["TASK_MANAGER_DATA_DIR"] = str(data_directory)
    os.environ.setdefault("DJANGO_DEBUG", "1")
    os.environ.setdefault("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost")
    # Django's Windows color detection reads the Console registry key when
    # stdout is a terminal; portable installs should not need that permission.
    os.environ.setdefault("WT_SESSION", "TaskManager")
    secret_path = data_directory / ".secret_key"
    if secret_path.exists():
        secret_key = secret_path.read_text(encoding="utf-8").strip()
    else:
        secret_key = secrets.token_urlsafe(48)
        secret_path.write_text(secret_key, encoding="utf-8")
    os.environ["DJANGO_SECRET_KEY"] = secret_key


def choose_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_for_server(url, server_thread):
    deadline = time.time() + 20
    while time.time() < deadline:
        if not server_thread.is_alive():
            raise RuntimeError("Веб-сервер завершив роботу під час запуску.")
        try:
            urllib.request.urlopen(url, timeout=1).close()
            return
        except (OSError, urllib.error.URLError):
            time.sleep(0.25)
    raise TimeoutError("Сервер не відповів за 20 секунд.")


def main():
    data_directory = get_data_directory()
    configure_environment(data_directory)
    import django
    from django.core.management import call_command
    from django.core.servers.basehttp import ThreadedWSGIServer, WSGIRequestHandler
    from django.core.wsgi import get_wsgi_application

    django.setup()
    call_command("migrate", interactive=False, verbosity=0)
    port = choose_port()
    server = ThreadedWSGIServer(("127.0.0.1", port), WSGIRequestHandler)
    server.daemon_threads = True
    server.set_app(get_wsgi_application())
    server_thread = threading.Thread(target=server.serve_forever, name="task-manager-server", daemon=True)
    server_thread.start()
    url = f"http://127.0.0.1:{port}/"
    wait_for_server(url, server_thread)
    if os.environ.get("TASK_MANAGER_NO_BROWSER") != "1":
        webbrowser.open(url)
    print("Task Manager запущен.")
    print(f"Адрес: {url}")
    print(f"Данные хранятся в: {data_directory}")
    print("Оставьте это окно открытым. Для остановки нажмите Ctrl+C.")
    try:
        while server_thread.is_alive():
            server_thread.join(timeout=1)
    except KeyboardInterrupt:
        print("\nОстанавливаю Task Manager…")
    finally:
        server.shutdown()
        server.server_close()
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        traceback.print_exc()
        print(f"Не удалось запустить Task Manager: {error}", file=sys.stderr)
        input("Нажмите Enter, чтобы закрыть это окно…")
        raise SystemExit(1)
