"""
careersync — Django settings.

Kept deliberately explicit (not condensed) so each block is easy to find
and extend as later modules (Channels, Celery, etc.) are added.
"""

from pathlib import Path
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Security
# ---------------------------------------------------------------------------
SECRET_KEY = config("SECRET_KEY", default="dev-only-insecure-key-change-me")
DEBUG = config("DEBUG", default=True, cast=bool)
ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="127.0.0.1,localhost").split(",")

# ---------------------------------------------------------------------------
# Applications
# ---------------------------------------------------------------------------
INSTALLED_APPS = [
    "daphne",             # Module 14: makes `runserver` serve ASGI (WebSockets) automatically
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "channels",           # Module 14: Real-time Chat (WebSocket support)

    # careersync apps — one added per module
    "accounts",          # Module 1: Auth & User Management
    "jobseeker",         # Module 2: Job Seeker Dashboard + Resume Upload
    "jobs",              # Module 3: Job Management
    "applications",      # Module 5: Application Management
    "dashboard",         # Module 6: Recruiter Dashboard
    "savedjobs",         # Module 7: Saved Jobs
    "reviews",           # Module 8: Company Reviews
    "certificates",      # Module 9: Certificate Management
    "resumeai",          # Module 10/12/18: Resume Analyzer + Match Score + Builder
    "recommendations",   # Module 11: Job Recommendation System
    "interviews",        # Module 13: Interview Scheduler
    "chat",              # Module 14: Real-time Chat
    "assessments",       # Module 15: Skill Assessment System
    "notifications",     # Module 16: Job Alerts & Notifications
    "verification",      # Module 17: Recruiter Verification
    "analytics",         # Module 19: Analytics Dashboard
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

ROOT_URLCONF = "careersync.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "notifications.context_processors.unread_notifications",  # Module 16
            ],
        },
    },
]

WSGI_APPLICATION = "careersync.wsgi.application"

# ---------------------------------------------------------------------------
# Channels (MODULE 14: Real-time Chat)
# ASGI_APPLICATION points at the ProtocolTypeRouter in asgi.py. Because
# "daphne" is listed first in INSTALLED_APPS above, Django's own `runserver`
# automatically serves both HTTP and WebSocket traffic through it — no
# separate process needed for local development.
# ---------------------------------------------------------------------------
ASGI_APPLICATION = "careersync.asgi.application"

CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer",
        # Single-process only — fine for dev/demo. For production with
        # multiple workers, switch to Redis so all workers share group state:
        # "BACKEND": "channels_redis.core.RedisChannelLayer",
        # "CONFIG": {"hosts": [(config("REDIS_HOST", default="127.0.0.1"), 6379)]},
    }
}

# ---------------------------------------------------------------------------
# Database
# Dev: SQLite. Schema is written MySQL-compatible — swapping the ENGINE below
# to django.db.backends.mysql + mysqlclient is the only change needed later.
# ---------------------------------------------------------------------------
DATABASES = {
    # "default": {
    #     "ENGINE": "django.db.backends.sqlite3",
    #     "NAME": BASE_DIR / "db.sqlite3",
    # }
    # MySQL (production) — uncomment and configure when ready:
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "careersync",
        "USER": "root",
        "PASSWORD": "2006",
        "HOST": "127.0.0.1",
        "PORT": "3306",
        "OPTIONS": {"charset": "utf8mb4"},
    }
}

# ---------------------------------------------------------------------------
# Custom user model (defined in accounts app — Module 1)
# ---------------------------------------------------------------------------
AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "accounts:profile"
LOGOUT_REDIRECT_URL = "accounts:login"

# ---------------------------------------------------------------------------
# Internationalization
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------------
# Static & Media files
# ---------------------------------------------------------------------------
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Resume/certificate upload constraints (enforced in forms.py)
ALLOWED_RESUME_EXTENSIONS = [".pdf", ".doc", ".docx"]
MAX_UPLOAD_SIZE_MB = 5

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------------------
# Email (used for password reset — Module 1, and alerts — Module 16)
# ---------------------------------------------------------------------------
EMAIL_BACKEND = config(
    "EMAIL_BACKEND",
    default="django.core.mail.backends.console.EmailBackend",  # prints to terminal in dev
)
DEFAULT_FROM_EMAIL = "careersync <no-reply@careersync.local>"
