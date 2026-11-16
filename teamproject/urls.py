"""Корневая конфигурация маршрутов проекта teamproject."""
from django.conf import settings
from django.contrib import admin
from django.urls import include, path

# Заголовки административной панели на русском языке.
admin.site.site_header = "TeamProject Manager: администрирование"
admin.site.site_title = "TeamProject Manager"
admin.site.index_title = "Управление данными системы"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("homepage.urls")),
    path("projects/", include("project_pages.urls")),
    path("tasks/", include("task_pages.urls")),
    path("reports/", include("report_pages.urls")),
]

# Панель отладки доступна по адресу /__debug__/ только если она подключена.
if "debug_toolbar" in settings.INSTALLED_APPS:
    urlpatterns.insert(0, path("__debug__/", include("debug_toolbar.urls")))

handler404 = "homepage.views.page_not_found"
