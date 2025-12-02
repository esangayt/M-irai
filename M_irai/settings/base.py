# Build paths inside the project like this: os.path.join(BASE_DIR, ...)
from decouple import config
from unipath import Path
import os

BASE_DIR = Path(__file__).ancestor(3)

SECRET_KEY = config("SECRET_KEY")
BASE_DOMAIN = "localhost"
PUBLIC_SCHEMA_NAME = "public"
# django-tenants configuration (OBLIGATORIO)
TENANT_MODEL = "customers.Client"  # app.Model
TENANT_DOMAIN_MODEL = "customers.Domain"  # app.Model

# Application definition

SHARED_APPS = [
    "unfold",  # before django.contrib.admin
    "unfold.contrib.import_export",  # optional, if django-import-export package is used

    "django_tenants",  # mandatory
    "customers",  # you must list the app where your tenant model resides in
    # "jazzmin",

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "storages",
    "import_export",
    "rest_framework",
    "drf_yasg",
    "corsheaders",
    "django_filters",
    "packages.product",
    "packages.home",
]

TENANT_APPS = [
    "packages.product",
    "packages.health",
    "packages.home",
]

INSTALLED_APPS = SHARED_APPS + [app for app in TENANT_APPS if app not in SHARED_APPS]

MIDDLEWARE = [
    'django_tenants.middleware.main.TenantMainMiddleware',
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# OBLIGATORIO para django-tenants
DATABASE_ROUTERS = (
    'django_tenants.routers.TenantSyncRouter',
)

ROOT_URLCONF = 'M_irai.urls'

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR.child("templates")],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = 'M_irai.wsgi.application'

# Password validation
# https://docs.djangoproject.com/en/2.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

LANGUAGE_CODE = config("APP_LANGUAGE_CODE", default="en-us")

TIME_ZONE = config("APP_TIMEZONE", default="UTC")

USE_I18N = True

USE_L10N = True

USE_TZ = True

LOCALE_PATHS = [BASE_DIR.child("locale")]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# REST Framework Configuration
REST_FRAMEWORK = {
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.LimitOffsetPagination',
    'PAGE_SIZE': 10,
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
    ],
}

# Logging Configuration - Structured JSON logging
LOG_LEVEL = config('LOG_LEVEL', default='INFO')

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            'format': '{"time": "%(asctime)s", "level": "%(levelname)s", "logger": "%(name)s", "message": "%(message)s"}',
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'json',
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR.child('logs').child('app.log'),
            'maxBytes': 1024 * 1024 * 10,  # 10MB
            'backupCount': 5,
            'formatter': 'json',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': LOG_LEVEL,
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': LOG_LEVEL,
            'propagate': False,
        },
        'django.request': {
            'handlers': ['console', 'file'],
            'level': 'ERROR',
            'propagate': False,
        },
    },
}

# Create logs directory if it doesn't exist
os.makedirs(BASE_DIR.child('logs'), exist_ok=True)

# AWS S3 Configuration
STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
        "OPTIONS": {
            "location": "hospital",
            "access_key": config('AWS_ACCESS_KEY_ID'),
            "secret_key": config('AWS_SECRET_ACCESS_KEY'),
            "bucket_name": config('AWS_BUCKET'),
            "region_name": config('AWS_DEFAULT_REGION'),
            "endpoint_url": config('AWS_S3_ENDPOINT_URL'),
            "signature_version": 's3v4',
        },
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

# ============================================================================
# UNFOLD ADMIN CONFIGURATION
# ============================================================================
from django.templatetags.static import static

UNFOLD = {
    "SITE_TITLE": "M-irai Admin",
    "SITE_HEADER": "Panel de Administración",
    "SITE_URL": "/",
    # "SITE_ICON": {
    #     "light": lambda request: static("icon-light.svg"),  # SVG o PNG
    #     "dark": lambda request: static("icon-dark.svg"),
    # },

    # Configuración de colores y tema
    # "COLORS": {
    #     "primary": {
    #         "50": "250 245 255",
    #         "100": "243 232 255",
    #         "200": "233 213 255",
    #         "300": "216 180 254",
    #         "400": "192 132 252",
    #         "500": "168 85 247",
    #         "600": "147 51 234",
    #         "700": "126 34 206",
    #         "800": "107 33 168",
    #         "900": "88 28 135",
    #         "950": "59 7 100",
    #     },
    # },

    # Estilos y apariencia - HABILITADO
    # "STYLES": [
    #     lambda request: static("css/unfold-custom.css"),
    # ],

    # "SCRIPTS": [
    #     lambda request: static("js/unfold-custom.js"),
    # ],

    # Sidebar
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": "Navegación",
                "separator": True,
                "items": [
                    {
                        "title": "Dashboard",
                        "icon": "dashboard",
                        "link": lambda request: "/admin/",
                        "permission": lambda request: request.user.is_authenticated,
                    },
                ],
            },
            {
                "title": "Catálogo",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Productos",
                        "icon": "shopping_bag",
                        "link": lambda request: "/admin/product/producto/",
                    },
                    {
                        "title": "Categorías",
                        "icon": "category",
                        "link": lambda request: "/admin/product/categoria/",
                    },
                    {
                        "title": "Imágenes",
                        "icon": "image",
                        "link": lambda request: "/admin/product/productoimagen/",
                    },
                    {
                        "title": "Videos",
                        "icon": "videocam",
                        "link": lambda request: "/admin/product/productovideo/",
                    },
                ],
            },
            {
                "title": "Configuración",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Sitio Web",
                        "icon": "settings",
                        "link": lambda request: "/admin/home/configuracionsitio/",
                    },
                    {
                        "title": "Tenants/Clientes",
                        "icon": "business",
                        "link": lambda request: "/admin/customers/client/",
                        "permission": lambda request: request.user.is_superuser,
                    },
                ],
            },
            {
                "title": "Sistema",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Usuarios",
                        "icon": "people",
                        "link": lambda request: "/admin/auth/user/",
                    },
                    {
                        "title": "Grupos",
                        "icon": "group",
                        "link": lambda request: "/admin/auth/group/",
                    },
                ],
            },
        ],
    },

    # Tabs y navegación
    "TABS": [
        {
            "models": [
                "product.producto",
            ],
            "items": [
                {
                    "title": "Todos los Productos",
                    "link": lambda request: "/admin/product/producto/",
                },
                {
                    "title": "Destacados",
                    "link": lambda request: "/admin/product/producto/?es_destacado__exact=1",
                },
                {
                    "title": "En Oferta",
                    "link": lambda request: "/admin/product/producto/?en_oferta__exact=1",
                },
                {
                    "title": "Entrega Inmediata",
                    "link": lambda request: "/admin/product/producto/?entrega_inmediata__exact=1",
                },
            ],
        },
    ],

    # Dashboard y widgets
    "DASHBOARD_CALLBACK": "M_irai.dashboard.dashboard_callback",

    # Extensiones
    # "EXTENSIONS": {
    #     "modeltranslation": {
    #         "flags": {
    #             "es": "🇪🇸",
    #             "en": "🇬🇧",
    #         },
    #     },
    # },

    # Configuraciones adicionales
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,

    # Environment badge
    # "ENVIRONMENT": config("ENVIRONMENT", default="development"),

    # Theme
    # "THEME": "dark",  # light or dark or auto
}

# Sentry (optional)
SENTRY_DSN = config('SENTRY_DSN', default='')
if SENTRY_DSN:
    import sentry_sdk
    from sentry_sdk.integrations.django import DjangoIntegration

    sentry_sdk.init(
        dsn=SENTRY_DSN,
        integrations=[DjangoIntegration()],
        traces_sample_rate=0.1,
        send_default_pii=True,
        enable_logs=True,
        profile_lifecycle="trace",
        profile_session_sample_rate=1.0,
    )
