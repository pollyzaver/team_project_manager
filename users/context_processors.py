"""Контекстный процессор навигации: признак менеджера задач."""


def navigation_context(request):
    """Переменные навигации, доступные во всех шаблонах."""
    return {
        "is_manager": (
            request.user.is_authenticated
            and request.user.has_perm("task_pages.change_task")
        ),
    }
