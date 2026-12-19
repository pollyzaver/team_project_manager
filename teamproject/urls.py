"""Корневая конфигурация маршрутов проекта teamproject."""
from django.conf import settings
from django.conf.urls.static import static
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
    path("users/", include("users.urls")),
]

# В режиме разработки раздаём загруженные файлы из MEDIA_ROOT.
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )

# Панель отладки доступна по адресу /__debug__/ только если она подключена.
if "debug_toolbar" in settings.INSTALLED_APPS:
    urlpatterns.insert(0, path("__debug__/", include("debug_toolbar.urls")))

handler404 = "homepage.views.page_not_found"
