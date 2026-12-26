from django.conf import settings
from django.db import models
from django.db import transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.urls import reverse
from django.utils import timezone

from .media import MEDIA_TYPES, attachment_path, media_extension, validate_media_file


class Task(models.Model):
    class Status(models.TextChoices):
        TODO = "todo", "До виконання"
        IN_PROGRESS = "in_progress", "У процесі"
        DONE = "done", "Виконано"

    class Priority(models.TextChoices):
        LOW = "low", "Низький"
        MEDIUM = "medium", "Середній"
        HIGH = "high", "Високий"

    title = models.CharField("Назва", max_length=200)
    description = models.TextField("Опис", blank=True)
    status = models.CharField(
        "Статус", max_length=20, choices=Status.choices, default=Status.TODO
    )
    priority = models.CharField(
        "Пріоритет", max_length=10, choices=Priority.choices, default=Priority.MEDIUM
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Власник",
        related_name="tasks",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    collaborators = models.ManyToManyField(
        settings.AUTH_USER_MODEL, verbose_name="Учасники", related_name="shared_tasks", blank=True
    )
    due_date = models.DateField("Термін виконання", null=True, blank=True)
    created_at = models.DateTimeField("Створено", auto_now_add=True)
    updated_at = models.DateTimeField("Оновлено", auto_now=True)

    class Meta:
        ordering = ["status", "due_date", "-created_at"]
        verbose_name = "завдання"
        verbose_name_plural = "завдання"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("tasks:detail", kwargs={"pk": self.pk})

    @property
    def is_overdue(self):
        return bool(self.due_date and self.due_date < timezone.localdate() and self.status != self.Status.DONE)


class Comment(models.Model):
    task = models.ForeignKey(Task, verbose_name="Завдання", related_name="comments", on_delete=models.CASCADE)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="Автор", on_delete=models.CASCADE)
    body = models.TextField("Коментар", max_length=2000)
    created_at = models.DateTimeField("Створено", auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = "коментар"
        verbose_name_plural = "коментарі"

    def __str__(self):
        return f"Коментар до {self.task} від {self.author}"


class TaskAttachment(models.Model):
    task = models.ForeignKey(Task, related_name="attachments", on_delete=models.CASCADE)
    file = models.FileField("Медіафайл", upload_to=attachment_path, validators=[validate_media_file])
    original_name = models.CharField("Назва файлу", max_length=255)
    created_at = models.DateTimeField("Додано", auto_now_add=True)

    class Meta:
        ordering = ["created_at", "pk"]
        verbose_name = "вкладення"
        verbose_name_plural = "вкладення"

    @property
    def content_type(self):
        return MEDIA_TYPES.get(media_extension(self.file.name), "application/octet-stream")

    @property
    def kind(self):
        return self.content_type.split("/", 1)[0]

    def __str__(self):
        return self.original_name


@receiver(post_delete, sender=TaskAttachment)
def remove_attachment_file(sender, instance, **kwargs):
    if instance.file.name:
        storage, name = instance.file.storage, instance.file.name
        transaction.on_commit(lambda: storage.delete(name))
