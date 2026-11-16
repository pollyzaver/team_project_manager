"""Конфигурация приложения task_pages."""
from django.apps import AppConfig


class TaskPagesConfig(AppConfig):
    """Настройки приложения task_pages."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "task_pages"
    verbose_name = "Задачи"
