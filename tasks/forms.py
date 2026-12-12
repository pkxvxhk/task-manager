from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Comment, Task


class BootstrapFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            kind = "form-select" if isinstance(field.widget, (forms.Select, forms.SelectMultiple)) else "form-control"
            field.widget.attrs["class"] = f"{field.widget.attrs.get('class', '')} {kind}".strip()
            if isinstance(field.widget, forms.SelectMultiple):
                field.widget.attrs.setdefault("size", 5)
            field.help_text = field.help_text


class TaskForm(BootstrapFormMixin, forms.ModelForm):
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["collaborators"].queryset = get_user_model().objects.exclude(pk=getattr(user, "pk", None))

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
