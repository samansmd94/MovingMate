from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

DEBUG = False
ALLOWED_HOSTS = []
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "apps.core.apps.CoreConfig",
    "apps.quotes.apps.QuotesConfig",
    "apps.notifications",
    "apps.dashboard",
    "apps.content",
    "apps.chatbot",
    "apps.accounts.apps.AccountsConfig",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "apps.core.security.ResponsePolicy",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "apps.core.localization.PublicLocaleMiddleware",
    "apps.core.analytics.Attribution",
    "django.middleware.common.CommonMiddleware",
    "apps.quotes.limits.UploadBoundary",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "apps.core.localization.public_context",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]
AUTH_USER_MODEL = "accounts.User"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": f"django.contrib.auth.password_validation.{validator}"}
    for validator in (
        "UserAttributeSimilarityValidator",
        "MinimumLengthValidator",
        "CommonPasswordValidator",
        "NumericPasswordValidator",
    )
]
LANGUAGE_CODE = "en"
LANGUAGES = [
    ("en", "English"),
    ("fa", "Persian"),
    ("pa", "Punjabi"),
    ("zh-hans", "Simplified Chinese"),
]
LOCALE_PATHS = [BASE_DIR / "locale"]
LANGUAGE_COOKIE_AGE = 365 * 24 * 60 * 60
LANGUAGE_COOKIE_HTTPONLY = True
LANGUAGE_COOKIE_SAMESITE = "Lax"
LANGUAGE_COOKIE_SECURE = True
ALLOW_TRANSLATION_DRAFTS = False
TIME_ZONE = "America/Vancouver"
USE_I18N = True
USE_TZ = True
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
_asset_manifest = BASE_DIR / "static/motion/version.txt"
ASSET_VERSION = _asset_manifest.read_text().strip() if _asset_manifest.is_file() else ""
MEDIA_ROOT = BASE_DIR / "private-media"
QUOTE_PHOTOS_ENABLED = False
QUOTE_RETENTION_MONTHS = 12
PHOTO_RETENTION_DAYS = 90
QUOTE_UPLOADS_PER_HOUR = 30
FILE_UPLOAD_HANDLERS = ["django.core.files.uploadhandler.TemporaryFileUploadHandler"]
DATA_UPLOAD_MAX_MEMORY_SIZE = 64 * 1024
DATA_UPLOAD_MAX_NUMBER_FILES = 10
DATA_UPLOAD_MAX_NUMBER_FIELDS = 20
EMAIL_BACKEND = "django.core.mail.backends.dummy.EmailBackend"
PAID_INTEGRATIONS_ENABLED = False

STAFF_MFA_KEY = ""
STAFF_SESSION_SECONDS = 8 * 3600
STAFF_IDLE_SECONDS = 30 * 60
STAFF_PAGE_SIZE = 25
NOTIFICATION_CHANNEL = "disabled"
NOTIFICATION_BATCH_SIZE = 10
NOTIFICATION_MAX_ATTEMPTS = 5
NOTIFICATION_LEASE_SECONDS = 120
STAFF_ORIGIN = ""
STAFF_RECIPIENT = ""
COMPANY_CONTACT = ""
CELERY_BROKER_URL = "memory://"
CELERY_TASK_IGNORE_RESULT = True
CELERY_TASK_SERIALIZER = "json"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_BROKER_CONNECTION_TIMEOUT = 4
CELERY_BROKER_TRANSPORT_OPTIONS = {"socket_timeout": 5, "socket_connect_timeout": 4}
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_BEAT_SYNC_EVERY = 1
CELERY_BEAT_SCHEDULE = {
    "daily-retention": {"task": "quotes.retention", "schedule": 86400.0},
    "dispatch-notifications": {"task": "notifications.dispatch", "schedule": 15.0},
}

CMS_ENABLED = False
EDITORIAL_IMAGE_MAX_BYTES = 5_000_000
EDITORIAL_MOCK_ENABLED = False
EDITORIAL_TIMEOUT = 15
EDITORIAL_QUEUE = "celery"
EDITORIAL_VIDEOS = ()
EDITORIAL_VIDEO_ROOT = BASE_DIR / "private-video"

# Optional local integrations. Provider credentials alone never switch these on.
REVIEW_MODE = "disabled"
REVIEW_PLACE_ID = ""
REVIEW_PROVIDER = None
REVIEW_APPROVED_IDS = frozenset()
CANONICAL_ORIGIN = ""
ANALYTICS_MODE = "disabled"
CAMPAIGN_SOURCES = ()
QUOTE_REQUESTS_PER_HOUR = 30
CHAT_RETENTION_DAYS = 90
RETENTION_ENABLED = False
