"""Контекстные процессоры проекта: данные, нужные во всех шаблонах."""
from project_pages.models import Project


def site_context(request):
    """Название системы и число проектов для общего шаблона."""
    return {
        "site_title": "TeamProject Manager",
        "projects_total": Project.objects.count(),
    }
