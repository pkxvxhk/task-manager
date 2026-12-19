from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Prefetch, Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CommentForm, SignUpForm, StyledAuthenticationForm, TaskFilterForm, TaskForm
from .models import Comment, Task, TaskAttachment


class TaskListView(LoginRequiredMixin, ListView):
    model = Task
    template_name = "tasks/task_list.html"
    context_object_name = "tasks"
    paginate_by = 10

    def get_queryset(self):
        queryset = Task.objects.filter(Q(owner=self.request.user) | Q(collaborators=self.request.user)).select_related("owner").distinct()
        self.filter_form = TaskFilterForm(self.request.GET or None)
        if self.filter_form.is_valid():
            data = self.filter_form.cleaned_data
            if data["status"]:
                queryset = queryset.filter(status=data["status"])
            if data["priority"]:
                queryset = queryset.filter(priority=data["priority"])
            if data["due_from"]:
                queryset = queryset.filter(due_date__gte=data["due_from"])
            if data["due_to"]:
                queryset = queryset.filter(due_date__lte=data["due_to"])
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter_form
        return context


class TaskDetailView(LoginRequiredMixin, DetailView):
    model = Task
    template_name = "tasks/task_detail.html"
    context_object_name = "task"

    def get_queryset(self):
        return Task.objects.filter(Q(owner=self.request.user) | Q(collaborators=self.request.user)).select_related("owner").prefetch_related("collaborators", "attachments", Prefetch("comments", queryset=Comment.objects.select_related("author"))).distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["comment_form"] = CommentForm()
        return context


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = "tasks/task_form.html"
    extra_context = {"form_title": "Створити завдання", "submit_label": "Зберегти завдання"}

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "user": self.request.user}

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class UserIsOwnerMixin(UserPassesTestMixin):
    def get_queryset(self):
        return super().get_queryset().filter(owner=self.request.user)

    def test_func(self):
        return self.get_object().owner_id == self.request.user.pk


class TaskUpdateView(LoginRequiredMixin, UserIsOwnerMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = "tasks/task_form.html"
    extra_context = {"form_title": "Редагувати завдання", "submit_label": "Зберегти зміни"}

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "user": self.request.user}


class TaskDeleteView(LoginRequiredMixin, UserIsOwnerMixin, DeleteView):
    model = Task
    template_name = "tasks/task_confirm_delete.html"
    success_url = reverse_lazy("tasks:list")


class AttachmentView(LoginRequiredMixin, View):
    def get(self, request, pk, attachment_pk):
        attachment = get_object_or_404(
            TaskAttachment.objects.filter(Q(task__owner=request.user) | Q(task__collaborators=request.user)).distinct(),
            task_id=pk, pk=attachment_pk,
        )
        try:
            file = attachment.file.open("rb")
        except FileNotFoundError as exc:
            raise Http404("Файл не знайдено.") from exc
        response = FileResponse(file, content_type=attachment.content_type,
                                as_attachment=request.GET.get("download") == "1", filename=attachment.original_name)
        response["X-Content-Type-Options"] = "nosniff"
        response["Content-Security-Policy"] = "default-src 'none'; sandbox"
        response["Cache-Control"] = "private, no-store"
        return response


class AttachmentDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk, attachment_pk):
        attachment = get_object_or_404(TaskAttachment, task_id=pk, pk=attachment_pk, task__owner=request.user)
        attachment.delete()
        return redirect("tasks:update", pk=pk)


class CommentCreateView(LoginRequiredMixin, View):
    def post(self, request, pk):
        task = get_object_or_404(Task.objects.filter(Q(owner=request.user) | Q(collaborators=request.user)), pk=pk)
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.task = task
            comment.author = request.user
            comment.save()
        return redirect(task.get_absolute_url())


class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = "registration/signup.html"
    success_url = reverse_lazy("tasks:list")

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response


class TaskLoginView(LoginView):
    template_name = "registration/login.html"
    authentication_form = StyledAuthenticationForm


class TaskLogoutView(LogoutView):
    http_method_names = ["post", "options"]
