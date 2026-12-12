from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import Task


class BootstrapFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            widget_class = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            classes = [part for part in (field.widget.attrs.get("class", ""), widget_class) if part]
            if self.is_bound and self[name].errors:
                classes.append("is-invalid")
            field.widget.attrs["class"] = " ".join(classes)


class TaskForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "description", "status", "priority", "due_date"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "due_date": forms.DateInput(attrs={"type": "date"}),
        }


class TaskFilterForm(BootstrapFormMixin, forms.Form):
    status = forms.ChoiceField(
        label="Статус",
        required=False,
        choices=[("", "Усі статуси"), *Task.Status.choices],
    )
    priority = forms.ChoiceField(
        label="Пріоритет",
        required=False,
        choices=[("", "Усі пріоритети"), *Task.Priority.choices],
    )


class StyledAuthenticationForm(BootstrapFormMixin, AuthenticationForm):
    pass
