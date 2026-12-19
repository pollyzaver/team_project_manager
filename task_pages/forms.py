"""Формы приложения task_pages: фильтр списка, создание и правка задач."""
from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from project_pages.models import Project
from task_pages.models import Task

# Варианты сортировки: ключ из адреса и подпись в выпадающем списке.
SORT_CHOICES = [
    ("due", "Сортировать по сроку"),
    ("name", "Сортировать по названию"),
    ("project", "Сортировать по проекту"),
    ("status", "Сортировать по статусу"),
]


def validate_task_name(value):
    """Валидатор названия: не короче трёх символов и не одни цифры."""
    text = value.strip()
    if len(text) < 3:
        raise ValidationError(
            "Название должно содержать не менее 3 символов."
        )
    if text.isdigit():
        raise ValidationError("Название не может состоять только из цифр.")


class TaskFilterForm(forms.Form):
    """Форма фильтрации списка задач (параметры приходят через GET).

    Фильтра по исполнителю нет: пользователь видит только свои задачи.
    """

    q = forms.CharField(
        required=False,
        max_length=100,
        label="Поиск",
        widget=forms.TextInput(attrs={
            "type": "search",
            "class": "form-control",
            "placeholder": "Поиск по задаче или проекту",
        }),
    )
    project = forms.ModelChoiceField(
        queryset=Project.objects.order_by("name"),
        required=False,
        empty_label="Все проекты",
        label="Проект",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    status = forms.ChoiceField(
        choices=[("", "Все статусы"), *Task.Status.choices],
        required=False,
        label="Статус",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    date = forms.DateField(
        required=False,
        label="Срок не позже",
        error_messages={"invalid": "Укажите корректную дату."},
        widget=forms.DateInput(attrs={
            "type": "date",
            "class": "form-control",
            "title": "Срок не позже даты",
        }),
    )
    sort = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        label="Сортировка",
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class TaskForm(forms.ModelForm):
    """Создание и редактирование задачи (общая форма для обоих случаев).

    Поле status в форму не входит: новая задача всегда «Новая», а
    завершается задача отдельным действием (метод Task.complete()).
    Исполнитель в форму тоже не входит: его назначает сервер (текущий
    пользователь), поэтому подменить его из браузера нельзя.
    """

    # Название объявлено явно, чтобы подключить пользовательский валидатор.
    name = forms.CharField(
        max_length=200,
        label="Название задачи",
        help_text="Кратко опишите, что нужно сделать.",
        validators=[validate_task_name],
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Например, Подготовить макеты страниц",
        }),
    )

    class Meta:
        model = Task
        # Пользователь управляет только этими полями модели.
        fields = ["name", "project", "due_date"]
        labels = {
            "project": "Проект",
            "due_date": "Срок выполнения",
        }
        help_texts = {
            "project": "Выберите проект, к которому относится задача.",
            "due_date": "Необязательно. Срок не может быть в прошлом.",
        }
        widgets = {
            "project": forms.Select(attrs={"class": "form-select"}),
            # format нужен, чтобы при правке дата подставлялась в поле
            # type="date" в виде ГГГГ-ММ-ДД.
            "due_date": forms.DateInput(
                attrs={"type": "date", "class": "form-control"},
                format="%Y-%m-%d",
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        # При создании владелец — текущий пользователь. Присваиваем его
        # сразу, чтобы clean() мог проверить занятость исполнителя.
        if user is not None and self.instance.pk is None:
            self.instance.assignee = user

    def clean_due_date(self):
        """Срок нельзя поставить на прошедшую дату.

        При правке уже существующей задачи неизменённый срок разрешён:
        иначе нельзя было бы сохранить задачу, срок которой прошёл.
        """
        due_date = self.cleaned_data["due_date"]
        if not due_date:
            return due_date
        unchanged = (
            self.instance.pk is not None
            and due_date == self.instance.due_date
        )
        if due_date < timezone.localdate() and not unchanged:
            raise ValidationError("Срок не может быть в прошлом.")
        return due_date

    def clean(self):
        """У исполнителя не может быть двух активных задач на одну дату."""
        cleaned_data = super().clean()
        assignee = None
        if self.instance.assignee_id:
            assignee = self.instance.assignee
        due_date = cleaned_data.get("due_date")
        # Проверяем только если оба поля прошли обычную проверку.
        if assignee and due_date:
            busy = (
                Task.objects.active()
                .for_date(due_date)
                .filter(assignee=assignee)
            )
            # При правке исключаем саму задачу, иначе она «конфликтует»
            # сама с собой.
            if self.instance.pk:
                busy = busy.exclude(pk=self.instance.pk)
            if busy.exists():
                raise ValidationError(
                    f"У вас уже есть другая активная задача на "
                    f"{due_date:%d.%m.%Y}."
                )
        return cleaned_data
