"""Настройки Django-проекта «Система управления командными проектами»."""
import importlib.util
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Ключ только для учебной разработки; в реальном проекте его прячут
# в переменные окружения.
SECRET_KEY = "django-insecure-teamproject-dev-key-change-me"

DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "homepage",
    "project_pages.apps.ProjectPagesConfig",
    "team_pages.apps.TeamPagesConfig",
    "task_pages.apps.TaskPagesConfig",
    "report_pages",
    "users",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "teamproject.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # Шаблоны уровня проекта (base.html, navigation.html, 404.html).
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                # Общие данные для всех страниц (название и число проектов).
                "teamproject.context_processors.site_context",
                # Признак менеджера для навигации (ПР14).
                "users.context_processors.navigation_context",
            ],
        },
    },
]

WSGI_APPLICATION = "teamproject.wsgi.application"

# База данных Django (ПР9): модели и миграции работают с db.sqlite3.
# Исходная база ПР7 (data/teamproject.sqlite) остаётся источником
# данных: из неё их переносит db/import_sqlite_to_orm.py.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation."
                "UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation."
                "MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation."
                "CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation."
                "NumericPasswordValidator",
    },
]

LANGUAGE_CODE = "ru-RU"

TIME_ZONE = "Europe/Moscow"

USE_I18N = True

USE_TZ = True

STATIC_URL = "static/"

# Загруженные пользователями файлы (изображения проектов) хранятся
# отдельно от статических ресурсов приложения.
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Django Debug Toolbar подключается только если пакет установлен
# (pip install django-debug-toolbar) и включён режим отладки.
if DEBUG and importlib.util.find_spec("debug_toolbar"):
    INSTALLED_APPS.append("debug_toolbar")
    MIDDLEWARE.insert(
        0, "debug_toolbar.middleware.DebugToolbarMiddleware"
    )
    INTERNAL_IPS = ["127.0.0.1"]

# Пользователи и аутентификация (ПР14).
# Своя модель пользователя вместо django.contrib.auth.models.User.
AUTH_USER_MODEL = "users.User"
# Куда отправлять неавторизованных, после входа и после выхода.
LOGIN_URL = "users:login"
LOGIN_REDIRECT_URL = "homepage:index"
LOGOUT_REDIRECT_URL = "homepage:index"

# Письма не отправляются по сети, а сохраняются в файлы каталога
# sent_emails/ (удобно для проверки восстановления пароля).
EMAIL_BACKEND = "django.core.mail.backends.filebased.EmailBackend"
EMAIL_FILE_PATH = BASE_DIR / "sent_emails"
DEFAULT_FROM_EMAIL = "teamproject@example.com"
