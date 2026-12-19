"""Формы приложения project_pages: загрузка изображения проекта."""
from django import forms

from project_pages.models import Project

# Верхняя граница размера изображения (2 МБ).
MAX_IMAGE_SIZE = 2 * 1024 * 1024


class ProjectImageForm(forms.ModelForm):
    """Загрузка и замена изображения проекта."""

    class Meta:
        model = Project
        fields = ["image"]
        labels = {"image": "Изображение проекта"}
        help_texts = {"image": "Файл JPG или PNG размером до 2 МБ."}
        widgets = {
            "image": forms.ClearableFileInput(
                attrs={"class": "form-control"}
            ),
        }

    def clean_image(self):
        """Ограничиваем размер загружаемого файла."""
        image = self.cleaned_data.get("image")
        # У уже сохранённого файла атрибута size-проверки не требуется:
        # проверяем только новую загрузку.
        if image and hasattr(image, "content_type"):
            if image.size > MAX_IMAGE_SIZE:
                raise forms.ValidationError(
                    "Размер файла не должен превышать 2 МБ."
                )
        return image
