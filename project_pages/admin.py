"""Регистрация моделей приложения project_pages в админ-панели."""
from django.contrib import admin
from django.db.models import Count

from project_pages.models import Project
from task_pages.models import Task


class TaskInline(admin.TabularInline):
    """Задачи проекта прямо в карточке проекта."""

    model = Task
    extra = 0
    fields = ("name", "assignee", "status", "due_date")
    show_change_link = True


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    """Проекты в админ-панели."""

    list_display = (
        "name", "manager", "status", "start_date", "end_date",
        "tasks_count",
    )
    list_filter = ("status",)
    search_fields = ("name", "manager")
    ordering = ("name",)
    list_per_page = 20
    inlines = (TaskInline,)

    def get_queryset(self, request):
        """Число задач считается одним запросом для всей таблицы."""
        return super().get_queryset(request).annotate(
            _tasks_count=Count("tasks")
        )

    @admin.display(description="Задач", ordering="_tasks_count")
    def tasks_count(self, obj):
        """Количество задач проекта (столбец таблицы)."""
        return obj._tasks_count
