from pathlib import Path
from uuid import uuid4

from django.core.exceptions import ValidationError


MEDIA_TYPES = {
    ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
    ".gif": "image/gif", ".webp": "image/webp", ".mp4": "video/mp4",
    ".webm": "video/webm", ".mp3": "audio/mpeg", ".wav": "audio/wav",
    ".ogg": "audio/ogg",
}
MAX_MEDIA_SIZE = 25 * 1024 * 1024
MAX_ATTACHMENTS = 5


def media_extension(name):
    return Path(name.replace("\\", "/")).suffix.lower()


def attachment_path(instance, filename):
    return f"tasks/{uuid4().hex}{media_extension(filename)}"


def validate_media_file(upload):
    extension = media_extension(upload.name)
    if extension not in MEDIA_TYPES:
        raise ValidationError("Оберіть підтримуваний файл зображення, відео або аудіо.")
    if upload.size > MAX_MEDIA_SIZE:
        raise ValidationError("Розмір кожного файлу має бути не більшим за 25 МБ.")
    position = upload.tell()
    try:
        upload.seek(0)
        header = upload.read(16)
    finally:
        upload.seek(position)
    signatures = {
        ".jpg": header.startswith(b"\xff\xd8\xff"),
        ".jpeg": header.startswith(b"\xff\xd8\xff"),
        ".png": header.startswith(b"\x89PNG\r\n\x1a\n"),
        ".gif": header.startswith((b"GIF87a", b"GIF89a")),
        ".webp": header.startswith(b"RIFF") and header[8:12] == b"WEBP",
        ".mp4": header[4:8] == b"ftyp",
        ".webm": header.startswith(b"\x1a\x45\xdf\xa3"),
        ".mp3": header.startswith(b"ID3") or (len(header) >= 2 and header[0] == 255 and header[1] & 0xE0 == 0xE0),
        ".wav": header.startswith(b"RIFF") and header[8:12] == b"WAVE",
        ".ogg": header.startswith(b"OggS"),
    }
    if not signatures[extension]:
        raise ValidationError("Вміст файлу не відповідає його медіаформату.")
