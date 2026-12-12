from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from tasks.models import Task


User = get_user_model()


class TaskViewTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="owner", password="pass-12345")
        self.other = User.objects.create_user(username="other", password="pass-12345")
        self.task = Task.objects.create(
            title="Write report",
            status=Task.Status.TODO,
            priority=Task.Priority.HIGH,
            owner=self.owner,
        )

    def test_task_pages_require_login(self):
        urls = [
            reverse("tasks:list"),
            reverse("tasks:create"),
            reverse("tasks:detail", args=[self.task.pk]),
            reverse("tasks:update", args=[self.task.pk]),
            reverse("tasks:delete", args=[self.task.pk]),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(response, f"{reverse('tasks:login')}?next={url}")

    def test_create_assigns_logged_in_user_as_owner(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse("tasks:create"),
            {
                "title": "My task",
                "description": "A short description",
                "status": Task.Status.IN_PROGRESS,
                "priority": Task.Priority.MEDIUM,
                "due_date": "2026-12-31",
            },
        )
        task = Task.objects.get(title="My task")
        self.assertRedirects(response, task.get_absolute_url())
        self.assertEqual(task.owner, self.owner)

    def test_owner_can_update_and_delete_task(self):
        self.client.force_login(self.owner)
        update_url = reverse("tasks:update", args=[self.task.pk])
        response = self.client.post(
            update_url,
            {
                "title": "Updated title",
                "description": "Updated",
                "status": Task.Status.DONE,
                "priority": Task.Priority.LOW,
                "due_date": "",
            },
        )
        self.assertRedirects(response, self.task.get_absolute_url())
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, "Updated title")
        self.assertEqual(self.task.status, Task.Status.DONE)

        delete_url = reverse("tasks:delete", args=[self.task.pk])
        self.assertEqual(self.client.get(delete_url).status_code, 200)
        response = self.client.post(delete_url)
        self.assertRedirects(response, reverse("tasks:list"))
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())

    def test_other_user_cannot_read_edit_or_delete_task(self):
        self.client.force_login(self.other)
        urls = [
            reverse("tasks:detail", args=[self.task.pk]),
            reverse("tasks:update", args=[self.task.pk]),
            reverse("tasks:delete", args=[self.task.pk]),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 404)

        self.assertEqual(Task.objects.get(pk=self.task.pk).title, "Write report")

    def test_list_filters_by_status_and_priority_and_only_shows_own_tasks(self):
        Task.objects.create(
            title="Another task",
            status=Task.Status.DONE,
            priority=Task.Priority.LOW,
            owner=self.owner,
        )
        Task.objects.create(
            title="Other user's task",
            status=Task.Status.TODO,
            priority=Task.Priority.HIGH,
            owner=self.other,
        )
        self.client.force_login(self.owner)
        response = self.client.get(reverse("tasks:list"), {"status": "todo", "priority": "high"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual([task.pk for task in response.context["tasks"]], [self.task.pk])

    def test_login_form_uses_bootstrap_classes(self):
        response = self.client.get(reverse("tasks:login"))
        self.assertContains(response, 'class="form-control"')

    def test_user_can_log_in_and_open_admin(self):
        login_response = self.client.post(
            reverse("tasks:login"),
            {"username": "owner", "password": "pass-12345"},
        )
        self.assertRedirects(login_response, reverse("tasks:list"))
        self.assertEqual(self.client.get(reverse("tasks:list")).status_code, 200)

        admin = User.objects.create_superuser(username="admin", password="admin-pass-12345")
        self.client.force_login(admin)
        admin_response = self.client.get("/admin/tasks/task/")
        self.assertEqual(admin_response.status_code, 200)
        self.assertContains(admin_response, "Write report")
