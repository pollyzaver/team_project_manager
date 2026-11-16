"""Регистрация моделей приложения task_pages в админ-панели."""
from django.contrib import admin

from task_pages.models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    """Задачи в админ-панели."""

    list_display = ("name", "project", "assignee", "status", "due_date")
    # Статус можно менять прямо в таблице, не открывая задачу.
    list_editable = ("status",)
    list_filter = ("status", "project", "due_date")
    # Поиск по названию задачи, проекта и имени исполнителя.
    search_fields = ("name", "project__name", "assignee__name")
    list_select_related = ("project", "assignee")
    date_hierarchy = "due_date"
    ordering = ("due_date", "pk")
    list_per_page = 20
    actions = ("mark_done",)

    @admin.action(description="Отметить выбранные задачи выполненными")
    def mark_done(self, request, queryset):
        """Групповое действие: одним запросом поставить статус «Выполнена»."""
        updated = queryset.update(status=Task.Status.DONE)
        self.message_user(request, f"Выполненными отмечено задач: {updated}.")
