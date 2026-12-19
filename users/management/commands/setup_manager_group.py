"""Создание группы «Менеджеры задач» с разрешениями (ПР14)."""
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

GROUP_NAME = "Менеджеры задач"
PERMISSIONS = ["view_task", "change_task", "complete_any_task"]


class Command(BaseCommand):
    help = "Создаёт группу «Менеджеры задач» и назначает ей разрешения."

    def handle(self, *args, **options):
        group, created = Group.objects.get_or_create(name=GROUP_NAME)
        # Полное имя разрешения: приложение.кодовое_имя; сами объекты
        # Permission привязаны к модели через ContentType.
        permissions = Permission.objects.filter(
            content_type__app_label="task_pages",
            codename__in=PERMISSIONS,
        )
        group.permissions.set(permissions)
        action = "создана" if created else "обновлена"
        self.stdout.write(
            f"Группа «{GROUP_NAME}» {action}: "
            f"{', '.join(p.codename for p in permissions)}"
        )
