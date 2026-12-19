"""Модель проекта (Django ORM)."""
from django.db import models
from django.urls import reverse


class Project(models.Model):
    """Проект, которым управляет команда."""

    class Status(models.TextChoices):
        """Статусы проекта: в базе хранится значение, а не имя."""

        ACTIVE = "Активен", "Активен"
        INACTIVE = "Не активен", "Не активен"

    # Прежние имена оставлены для кода, который их уже использует.
    STATUS_ACTIVE = Status.ACTIVE
    STATUS_INACTIVE = Status.INACTIVE
    STATUS_CHOICES = Status.choices

    name = models.CharField(
        max_length=200,
        verbose_name="Название",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание",
    )
    manager = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Руководитель",
    )
    # Даты необязательны: в базе ПР7 они могли быть NULL.
    start_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Дата начала",
    )
    end_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Дата окончания",
    )
    status = models.CharField(
        max_length=50,
        choices=STATUS_CHOICES,
        default=STATUS_ACTIVE,
        verbose_name="Статус",
    )
    # Файл хранится в каталоге MEDIA_ROOT/projects/, а в базе — путь к нему.
    image = models.ImageField(
        upload_to="projects/",
        blank=True,
        verbose_name="Изображение",
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Проект"
        verbose_name_plural = "Проекты"

    def get_absolute_url(self):
        """Адрес карточки проекта; по нему работает «Смотреть на сайте»."""
        return reverse("projects:detail", args=[self.pk])

    def is_active(self):
        """Проверить, активен ли проект (используется в шаблоне)."""
        return self.status == self.STATUS_ACTIVE

    def __str__(self):
        return self.name
