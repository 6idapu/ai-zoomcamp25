from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .models import Task

def task_list(request):
    tasks = Task.objects.all().order_by('-created_at')
    return render(request, 'todo/task_list.html', {'tasks': tasks})

def task_create(request):
    if request.method == 'POST':
        title = request.POST['title']
        description = request.POST.get('description', '')
        due_date = request.POST.get('due_date', None)
        if due_date:
            due_date = timezone.datetime.fromisoformat(due_date)
        Task.objects.create(
            title=title,
            description=description,
            due_date=due_date
        )
        return redirect('task_list')
    return render(request, 'todo/task_form.html', {'task': None})

def task_toggle(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.completed = not task.completed
    task.save()
    return redirect('task_list')

def task_delete(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.delete()
    return redirect('task_list')

