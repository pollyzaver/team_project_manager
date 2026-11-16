"""Регистрация моделей приложения team_pages в админ-панели."""
from django.contrib import admin

from task_pages.models import Task
from team_pages.models import Member, Team


class MemberInline(admin.TabularInline):
    """Участники команды прямо в карточке команды."""

    model = Member
    extra = 0
    show_change_link = True


class AssignedTaskInline(admin.TabularInline):
    """Задачи участника прямо в карточке участника."""

    model = Task
    extra = 0
    fields = ("name", "project", "status", "due_date")
    show_change_link = True


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    """Команды в админ-панели."""

    list_display = ("name", "project")
    list_select_related = ("project",)
    search_fields = ("name", "project__name")
    ordering = ("name",)
    inlines = (MemberInline,)


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    """Участники в админ-панели."""

    list_display = ("name", "role", "team")
    list_select_related = ("team",)
    list_filter = ("role", "team")
    search_fields = ("name", "role", "team__name")
    ordering = ("name",)
    inlines = (AssignedTaskInline,)
