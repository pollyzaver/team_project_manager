"""Страницы задач: список, карточка, создание, правка и завершение."""
from django.core.paginator import Paginator
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from task_pages.forms import TaskFilterForm, TaskForm
from task_pages.models import Task

PER_PAGE = 5

# Допустимые поля сортировки. Пользователь выбирает ключ, а в order_by()
# попадает только значение из этого словаря. Задачи без срока при
# сортировке по сроку уходят в конец списка.
SORT_FIELDS = {
    "due": F("due_date").asc(nulls_last=True),
    "name": "name",
    "project": "project__name",
    "assignee": "assignee__name",
    "status": "status",
}


def tasks(request):
    """Список задач: поиск, фильтры, сортировка и постраничный вывод.

    Параметры GET проверяет форма TaskFilterForm: неверная дата или
    несуществующий проект не приводят к исключению, а показывают ошибку.
    """
    # request.GET or None: без параметров форма остаётся несвязанной.
    form = TaskFilterForm(request.GET or None)
    form_valid = form.is_bound and form.is_valid()
    error = None
    sort = "due"

    # with_related() (select_related) подгружает проект и исполнителя
    # тем же запросом, поэтому шаблон не делает запрос на каждую задачу.
    tasks_list = Task.objects.with_related()

    if form_valid:
        data = form.cleaned_data
        query = data["q"].strip()

        # Поиск по названию задачи, проекта или имени исполнителя.
        if query:
            tasks_list = tasks_list.filter(
                Q(name__icontains=query)
                | Q(project__name__icontains=query)
                | Q(assignee__name__icontains=query)
            )
        # Фильтры по проекту и исполнителю (в cleaned_data уже объекты).
        if data["project"]:
            tasks_list = tasks_list.filter(project=data["project"])
        if data["assignee"]:
            tasks_list = tasks_list.filter(assignee=data["assignee"])
        if data["status"]:
            tasks_list = tasks_list.filter(status=data["status"])
        # Фильтр «срок не позже даты»; задачи без срока в него не входят.
        if data["date"]:
            tasks_list = tasks_list.filter(due_date__lte=data["date"])
        sort = data["sort"] or "due"
    elif form.is_bound:
        # Параметры неверные: фильтры не применяем, показываем ошибку.
        error = "Проверьте корректность параметров фильтрации."

    # Сортировка, а при равных значениях — по идентификатору.
    tasks_list = tasks_list.order_by(SORT_FIELDS[sort], "pk")

    # Пагинация применяется после фильтров и сортировки.
    paginator = Paginator(tasks_list, PER_PAGE)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "tasks": page_obj,
        "page_obj": page_obj,
        "form": form,
        "error": error,
    }
    return render(request, "task_pages/task_list.html", context)


def task_detail(request, task_id):
    """Карточка задачи: исполнитель, срок, статус и проект."""
    task = get_object_or_404(
        Task.objects.with_related(),
        pk=task_id,
    )
    context = {
        "task": task,
        "project": task.project,
    }
    return render(request, "task_pages/task_detail.html", context)


def task_create(request):
    """Создание задачи: GET показывает пустую форму, POST сохраняет."""
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            # save() создаёт объект; статус берётся из default модели.
            task = form.save()
            return redirect(task)
    else:
        form = TaskForm()
    context = {"form": form, "task": None}
    return render(request, "task_pages/task_form.html", context)


def task_update(request, task_id):
    """Редактирование активной задачи (instance связывает форму с ней)."""
    task = get_object_or_404(Task.objects.active(), pk=task_id)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect(task)
    else:
        form = TaskForm(instance=task)
    context = {"form": form, "task": task}
    return render(request, "task_pages/task_form.html", context)


@require_POST
def task_complete(request, task_id):
    """Завершение задачи: только POST; запись остаётся, меняется статус."""
    task = get_object_or_404(Task.objects.active(), pk=task_id)
    task.complete()
    return redirect("tasks:list")
