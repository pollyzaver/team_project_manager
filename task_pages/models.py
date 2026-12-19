"""Модель задачи (Django ORM)."""
from django.conf import settings
from django.db import models
from django.urls import reverse

from project_pages.models import Project

# Подписи статусов для страницы задачи (как в классе Task из ПР3).
STATUS_TEXT = {
    "Выполнена": "Завершено",
    "В работе": "В процессе",
    "Новая": "Ожидает начала",
}


class TaskQuerySet(models.QuerySet):
    """Повторно используемые условия отбора задач.

    Методы возвращают QuerySet, поэтому их можно соединять в цепочку:
    Task.objects.active().for_date(day).
    """

    def active(self):
        """Невыполненные задачи (новые и в работе)."""
        return self.exclude(status=Task.Status.DONE)

    def completed(self):
        """Выполненные задачи."""
        return self.filter(status=Task.Status.DONE)

    def for_date(self, day):
        """Задачи, срок которых выпадает точно на указанный день."""
        return self.filter(due_date=day)

    def with_related(self):
        """Подгрузить проект и исполнителя тем же запросом."""
        return self.select_related("project", "assignee")


class Task(models.Model):
    """Задача проекта, назначенная участнику команды."""

    class Status(models.TextChoices):
        """Статусы задачи: в базе хранится значение, а не имя."""

        NEW = "Новая", "Новая"
        IN_PROGRESS = "В работе", "В работе"
        DONE = "Выполнена", "Выполнена"

    # Прежние имена оставлены для кода, который их уже использует.
    STATUS_NEW = Status.NEW
    STATUS_IN_PROGRESS = Status.IN_PROGRESS
    STATUS_DONE = Status.DONE
    STATUS_CHOICES = Status.choices

    name = models.CharField(
        max_length=200,
        verbose_name="Название",
    )
    status = models.CharField(
        max_length=50,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
        verbose_name="Статус",
    )
    # Срок необязателен: у задачи его может не быть (NULL).
    due_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Срок выполнения",
    )
    # PROTECT запрещает удалять проект или участника, пока на них
    # ссылаются задачи: так сохраняется история работы.
    project = models.ForeignKey(
        Project,
        on_delete=models.PROTECT,
        related_name="tasks",
        verbose_name="Проект",
    )
    # Исполнитель — пользователь системы; он же владелец задачи.
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="tasks",
        verbose_name="Исполнитель",
    )

    objects = TaskQuerySet.as_manager()

    class Meta:
        ordering = ["pk"]
        verbose_name = "Задача"
        verbose_name_plural = "Задачи"
        # Пользовательское разрешение: завершать задачи любых
        # исполнителей (по умолчанию — только свои).
        permissions = [
            ("complete_any_task", "Может завершать любые задачи"),
        ]

    def get_absolute_url(self):
        """Адрес карточки задачи."""
        return reverse("tasks:detail", args=[self.pk])

    def is_completed(self):
        """Проверить, выполнена ли задача (используется в шаблоне)."""
        return self.status == self.STATUS_DONE

    def get_status_text(self):
        """Вернуть статус задачи в читаемом виде."""
        return STATUS_TEXT.get(self.status, "Статус не определён")

    def complete(self):
        """Отметить задачу выполненной и сохранить только статус."""
        self.status = self.STATUS_DONE
        self.save(update_fields=["status"])

    def __str__(self):
        return self.name
