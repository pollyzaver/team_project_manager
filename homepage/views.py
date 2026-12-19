"""Главная страница (TemplateView) и обработчик ошибки 404."""
from django.shortcuts import render
from django.views.generic import TemplateView

from teamproject.utils import DataMixin


class IndexView(DataMixin, TemplateView):
    """Главная страница с описанием системы и ссылками на разделы."""

    template_name = "homepage/index.html"
    title_page = "Главная"


def page_not_found(request, exception):
    """Собственная страница ошибки 404 (подключена через handler404)."""
    return render(request, "404.html", status=404)
