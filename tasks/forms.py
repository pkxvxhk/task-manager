from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.db import transaction

from .media import MAX_ATTACHMENTS, validate_media_file
from .models import Comment, Task, TaskAttachment


class BootstrapFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            kind = "form-select" if isinstance(field.widget, (forms.Select, forms.SelectMultiple)) else "form-control"
            field.widget.attrs["class"] = f"{field.widget.attrs.get('class', '')} {kind}".strip()
            if isinstance(field.widget, forms.SelectMultiple):
                field.widget.attrs.setdefault("size", 5)
            field.help_text = field.help_text


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MediaFilesField(forms.FileField):
    widget = MultipleFileInput

    def clean(self, data, initial=None):
        if not data:
            return []
        files = data if isinstance(data, (list, tuple)) else [data]
        return [super(MediaFilesField, self).clean(file, initial) for file in files]


class TaskForm(BootstrapFormMixin, forms.ModelForm):
    media_files = MediaFilesField(
        label="Медіафайли", required=False, validators=[validate_media_file],
        help_text="Зображення, відео або аудіо. До 5 файлів на завдання, кожен до 25 МБ.",
        widget=MultipleFileInput(attrs={"accept": ".jpg,.jpeg,.png,.gif,.webp,.mp4,.webm,.mp3,.wav,.ogg"}),
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["collaborators"].queryset = get_user_model().objects.exclude(pk=getattr(user, "pk", None))

    def clean_media_files(self):
        files = self.cleaned_data["media_files"]
        existing = self.instance.attachments.count() if self.instance.pk else 0
        if existing + len(files) > MAX_ATTACHMENTS:
            raise forms.ValidationError("До одного завдання можна додати не більше 5 файлів.")
        return files

    @transaction.atomic
    def save(self, commit=True):
        task = super().save(commit=commit)
        if commit:
            for upload in self.cleaned_data.get("media_files", []):
                name = upload.name.replace("\\", "/").rsplit("/", 1)[-1][:255]
                TaskAttachment.objects.create(task=task, file=upload, original_name=name)
        return task

    class Meta:
        model = Task
        fields = ["title", "description", "status", "priority", "due_date", "collaborators"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4}), "due_date": forms.DateInput(attrs={"type": "date"})}


class TaskFilterForm(BootstrapFormMixin, forms.Form):
    status = forms.ChoiceField(label="Статус", required=False, choices=[("", "Усі статуси"), *Task.Status.choices])
    priority = forms.ChoiceField(label="Пріоритет", required=False, choices=[("", "Усі пріоритети"), *Task.Priority.choices])
    due_from = forms.DateField(label="Термін від", required=False, widget=forms.DateInput(attrs={"type": "date"}))
    due_to = forms.DateField(label="Термін до", required=False, widget=forms.DateInput(attrs={"type": "date"}))


class CommentForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["body"]
        widgets = {"body": forms.Textarea(attrs={"rows": 3, "placeholder": "Напишіть коментар…"})}


class SignUpForm(BootstrapFormMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "email")


class StyledAuthenticationForm(BootstrapFormMixin, AuthenticationForm):
    pass
