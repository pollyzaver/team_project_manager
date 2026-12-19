"""Страницы задач на классовых представлениях (CBV)."""
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import (
    CreateView, DetailView, ListView, UpdateView,
)

from task_pages.forms import TaskFilterForm, TaskForm
from task_pages.models import Task
from teamproject.utils import DataMixin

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


class TaskListView(DataMixin, ListView):
    """Список задач: поиск, фильтры, сортировка и пагинация.

    Число записей на странице (paginate_by = 5) берётся из DataMixin.
    """

    model = Task
    template_name = "task_pages/task_list.html"
    # Имя переменной со списком в шаблоне.
    context_object_name = "tasks"
    # Пустой список допустим: вместо 404 шаблон покажет «не найдены».
    allow_empty = True
    title_page = "Задачи"
    extra_context = {
        "page_description": "Просмотр и фильтрация задач проектов",
    }

    def get_queryset(self):
        """Выборка задач с учётом параметров фильтра и сортировки."""
        # request.GET or None: без параметров форма остаётся несвязанной.
        self.filter_form = TaskFilterForm(self.request.GET or None)
        filter_valid = (
            self.filter_form.is_bound and self.filter_form.is_valid()
        )
        self.error = None
        sort = "due"

        # with_related() (select_related) подгружает проект и исполнителя
        # тем же запросом, поэтому шаблон не делает запрос на задачу.
        tasks = Task.objects.with_related()

        if filter_valid:
            data = self.filter_form.cleaned_data
            query = data["q"].strip()
            # Поиск по названию задачи, проекта или имени исполнителя.
            if query:
                tasks = tasks.filter(
                    Q(name__icontains=query)
                    | Q(project__name__icontains=query)
                    | Q(assignee__name__icontains=query)
                )
            if data["project"]:
                tasks = tasks.filter(project=data["project"])
            if data["assignee"]:
                tasks = tasks.filter(assignee=data["assignee"])
            if data["status"]:
                tasks = tasks.filter(status=data["status"])
            # Срок не позже даты; задачи без срока в фильтр не входят.
            if data["date"]:
                tasks = tasks.filter(due_date__lte=data["date"])
            sort = data["sort"] or "due"
        elif self.filter_form.is_bound:
            # Неверные параметры: фильтры не применяем, показываем ошибку.
            self.error = "Проверьте корректность параметров фильтрации."

        # При равных значениях порядок задаёт идентификатор.
        return tasks.order_by(SORT_FIELDS[sort], "pk")

    def get_context_data(self, **kwargs):
        """Дополняет контекст формой, ошибкой и числом задач."""
        # Стандартный контекст ListView (tasks, page_obj, paginator).
        context = super().get_context_data(**kwargs)
        context["form"] = self.filter_form
        context["error"] = self.error
        # Всего задач по текущим фильтрам (а не только на странице).
        context["total_tasks"] = self.object_list.count()
        return self.get_mixin_context(context)


class TaskDetailView(DataMixin, DetailView):
    """Карточка задачи: исполнитель, срок, статус и проект."""

    model = Task
    template_name = "task_pages/task_detail.html"
    context_object_name = "task"
    # Имя параметра в URL (<int:task_id>), а не стандартное pk.
    pk_url_kwarg = "task_id"

    def get_queryset(self):
        """Проект и исполнитель загружаются одним запросом."""
        return Task.objects.with_related()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Заголовок формируется динамически — по названию задачи.
        return self.get_mixin_context(
            context,
            title=self.object.name,
            project=self.object.project,
        )


class TaskCreateView(DataMixin, CreateView):
    """Создание задачи. GET — пустая форма, POST — проверка и сохранение.

    Валидацию (прошедший срок, занятость исполнителя) выполняет TaskForm.
    """

    model = Task
    form_class = TaskForm
    template_name = "task_pages/task_form.html"
    success_url = reverse_lazy("tasks:list")
    title_page = "Новая задача"


class TaskUpdateView(DataMixin, UpdateView):
    """Редактирование активной задачи (выполненные менять нельзя)."""

    model = Task
    form_class = TaskForm
    template_name = "task_pages/task_form.html"
    context_object_name = "task"
    pk_url_kwarg = "task_id"
    success_url = reverse_lazy("tasks:list")
    title_page = "Редактирование задачи"

    def get_queryset(self):
        # Выполненная или несуществующая задача даёт 404.
        return Task.objects.active()


@require_POST
def task_complete(request, task_id):
    """Завершение задачи: только POST; запись остаётся, меняется статус."""
    task = get_object_or_404(Task.objects.active(), pk=task_id)
    task.complete()
    return redirect("tasks:list")
