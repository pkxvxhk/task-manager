from django.conf import settings
from django.db import models
from django.urls import reverse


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
