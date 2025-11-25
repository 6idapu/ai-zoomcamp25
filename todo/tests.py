from django.test import TestCase
from django.utils import timezone
from django.urls import reverse
from .models import Task

class TaskModelTest(TestCase):

    def test_create_task(self):
        task = Task.objects.create(
            title="Test Task",
            description="A simple task",
            due_date=timezone.now() + timezone.timedelta(days=1)
        )
        self.assertEqual(str(task), "Test Task")
        self.assertFalse(task.completed)
        self.assertIsNotNone(task.created_at)

    def test_task_default_status(self):
        task = Task.objects.create(title="Another Task")
        self.assertFalse(task.completed)


class TaskViewsTest(TestCase):

    def setUp(self):
        self.task = Task.objects.create(
            title="Sample Task",
            description="Sample description",
            due_date=timezone.now() + timezone.timedelta(hours=2)
        )

    def test_task_list_view(self):
        response = self.client.get(reverse('task_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sample Task")
        self.assertTemplateUsed(response, 'todo/task_list.html')

    def test_task_create_view(self):
        response = self.client.post(reverse('task_create'), {
            'title': 'New Task',
            'description': 'Description here',
            'due_date': (timezone.now() + timezone.timedelta(days=1)).strftime('%Y-%m-%dT%H:%M')
        })
        self.assertEqual(response.status_code, 302)  # Redirect after POST
        self.assertEqual(Task.objects.count(), 2)
        new_task = Task.objects.get(title="New Task")
        self.assertEqual(new_task.description, "Description here")

    def test_task_toggle_view(self):
        self.assertFalse(self.task.completed)
        response = self.client.get(reverse('task_toggle', args=[self.task.id]))
        self.assertEqual(response.status_code, 302)
        self.task.refresh_from_db()
        self.assertTrue(self.task.completed)

        # Toggle back
        response = self.client.get(reverse('task_toggle', args=[self.task.id]))
        self.task.refresh_from_db()
        self.assertFalse(self.task.completed)

    def test_task_delete_view(self):
        self.assertEqual(Task.objects.count(), 1)
        response = self.client.get(reverse('task_delete', args=[self.task.id]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Task.objects.count(), 0)

    def test_task_delete_nonexistent(self):
        response = self.client.get(reverse('task_delete', args=[999]))
        self.assertEqual(response.status_code, 404)

    def test_task_create_form_get(self):
        response = self.client.get(reverse('task_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'todo/task_form.html')



