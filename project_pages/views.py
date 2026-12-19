"""Страницы проектов на классовых представлениях (CBV)."""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q
from django.urls import reverse
from django.views.generic import DetailView, ListView, UpdateView

from project_pages.forms import ProjectImageForm
from project_pages.models import Project
from task_pages.models import Task
from teamproject.utils import DataMixin

# Допустимые варианты сортировки: значение параметра sort из адреса
# сопоставляется с полем модели, а не подставляется в order_by() как есть.
SORT_FIELDS = {
    "name": "name",
    "manager": "manager",
    "start": "start_date",
    "tasks": "-tasks_count",
}
SORT_OPTIONS = [
    ("name", "названию"),
    ("manager", "руководителю"),
    ("start", "дате начала"),
    ("tasks", "числу задач"),
]


class ProjectListView(DataMixin, ListView):
    """Список проектов: поиск, фильтр по статусу, сортировка, страницы."""

    model = Project
    template_name = "project_pages/project_list.html"
    context_object_name = "projects"
    title_page = "Проекты"

    def get_queryset(self):
        self.query = self.request.GET.get("q", "").strip()
        self.status = self.request.GET.get("status", "").strip()
        self.sort = self.request.GET.get("sort", "name")
        if self.sort not in SORT_FIELDS:
            self.sort = "name"

        # annotate(Count) добавляет каждому проекту число его задач.
        projects = Project.objects.annotate(tasks_count=Count("tasks"))

        # Поиск по нескольким полям сразу (условие ИЛИ через Q).
        if self.query:
            projects = projects.filter(
                Q(name__icontains=self.query)
                | Q(description__icontains=self.query)
                | Q(manager__icontains=self.query)
            )
        # Фильтр по статусу: принимаем только известные значения.
        if self.status in Project.Status.values:
            projects = projects.filter(status=self.status)
        else:
            self.status = ""
        return projects.order_by(SORT_FIELDS[self.sort], "pk")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            "query": self.query,
            "selected_status": self.status,
            "statuses": Project.Status.choices,
            "sort": self.sort,
            "sort_options": SORT_OPTIONS,
        })
        return self.get_mixin_context(context)


class ProjectDetailView(DataMixin, DetailView):
    """Карточка проекта: данные, команда, задачи и прогресс."""

    model = Project
    template_name = "project_pages/project_detail.html"
    context_object_name = "project"
    pk_url_kwarg = "project_id"

    def get_queryset(self):
        # select_related подгружает команду одним запросом с проектом,
        # prefetch_related — задачи и участников отдельными запросами.
        return (
            Project.objects
            .select_related("team")
            .prefetch_related("tasks", "team__members")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Сводные показатели одним запросом: всего задач и выполненных.
        totals = self.object.tasks.aggregate(
            total=Count("pk"),
            done=Count("pk", filter=Q(status=Task.Status.DONE)),
        )
        progress = 0
        if totals["total"]:
            progress = int(totals["done"] / totals["total"] * 100)
        return self.get_mixin_context(
            context,
            title=self.object.name,
            tasks_total=totals["total"],
            progress=progress,
        )


class ProjectImageView(LoginRequiredMixin, DataMixin, UpdateView):
    """Загрузка или замена изображения проекта (файл приходит в FILES).

    UpdateView сам передаёт форме request.POST и request.FILES.
    """

    model = Project
    form_class = ProjectImageForm
    template_name = "project_pages/project_image.html"
    context_object_name = "project"
    pk_url_kwarg = "project_id"
    title_page = "Изображение проекта"

    def get_success_url(self):
        return reverse("projects:detail", args=[self.object.pk])
