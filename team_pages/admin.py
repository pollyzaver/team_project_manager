"""Регистрация модели Team в админ-панели."""
from django.contrib import admin

from team_pages.models import Team
from users.models import User


class MemberInline(admin.TabularInline):
    """Участники команды прямо в карточке команды."""

    model = User
    extra = 0
    fields = ("username", "name", "role")
    show_change_link = True


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    """Команды в админ-панели."""

    list_display = ("name", "project")
    list_select_related = ("project",)
    search_fields = ("name", "project__name")
    ordering = ("name",)
    inlines = (MemberInline,)
