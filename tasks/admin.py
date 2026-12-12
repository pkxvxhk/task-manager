from django.contrib import admin

from .models import Comment, Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "status", "priority", "due_date", "updated_at")
    list_filter = ("status", "priority", "due_date")
    search_fields = ("title", "description", "owner__username")
    ordering = ("status", "due_date")
    filter_horizontal = ("collaborators",)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("task", "author", "created_at")
    search_fields = ("task__title", "author__username", "body")
