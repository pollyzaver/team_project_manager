"""Админ-панель пользовательской модели."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from task_pages.models import Task
from users.models import User


class TaskInline(admin.TabularInline):
    """Задачи пользователя прямо в его карточке."""

    model = Task
    extra = 0
    fields = ("name", "project", "status", "due_date")
    show_change_link = True


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Пользователи: поля name, role, team добавлены к стандартным."""

    list_display = (
        "id", "username", "name", "role", "team", "email",
        "is_staff", "is_active",
    )
    list_display_links = ("id", "username")
    list_select_related = ("team",)
    list_filter = ("is_staff", "is_active", "team")
    search_fields = ("username", "name", "email")
    ordering = ("name",)
    list_per_page = 20
    inlines = (TaskInline,)

    fieldsets = UserAdmin.fieldsets + (
        ("Дополнительная информация", {
            "fields": ("name", "role", "team"),
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Дополнительная информация", {
            "fields": ("name", "email", "role", "team"),
        }),
    )
