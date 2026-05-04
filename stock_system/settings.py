"""
Django settings for stock_system project.

Django 6 + Unfold Admin + django-import-export + Tailwind CDN
"""

import os
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "django-insecure-stock-system-dev-key-change-in-production-x9$k2m"

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ["*"]

# Application definition
INSTALLED_APPS = [
    # Unfold must be before django.contrib.admin
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "unfold.contrib.inlines",
    "unfold.contrib.import_export",

    # django-import-export
    "import_export",

    # Django built-in
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",

    # Project apps
    "core",
    "products",
    "inventory",
    "suppliers",
    "orders",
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

ROOT_URLCONF = "stock_system.urls"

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
                "core.context_processors.dashboard_stats",
            ],
        },
    },
]

WSGI_APPLICATION = "stock_system.wsgi.application"

# Database
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Shanghai"
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = "static/"
STATICFILES_DIRS = [
    BASE_DIR / "static",
]
STATIC_ROOT = BASE_DIR / "staticfiles"

# Media files (User uploads)
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# Default primary key field type
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Login settings
LOGIN_URL = "/admin/login/"
LOGIN_REDIRECT_URL = "/"

# =============================================================================
# Unfold Admin Configuration
# =============================================================================
UNFOLD = {
    "SITE_TITLE": "Stock Management System",
    "SITE_HEADER": "Stock Management",
    "SITE_SYMBOL": "inventory",  # Material icon name
    "SHOW_CUSTOMS": True,
    "COLORS": {
        "primary": {
            "50": "250 245 255",
            "100": "243 232 255",
            "200": "233 213 255",
            "300": "216 180 254",
            "400": "192 132 252",
            "500": "168 85 247",
            "600": "147 51 234",
            "700": "126 34 206",
            "800": "107 33 168",
            "900": "88 28 135",
            "950": "59 7 100",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": "Navigation",
                "separator": True,
                "items": [
                    {
                        "title": "Dashboard",
                        "icon": "dashboard",
                        "link": "/",
                    },
                ],
            },
            {
                "title": "Inventory Management",
                "separator": True,
                "items": [
                    {
                        "title": "Products",
                        "icon": "shopping_cart",
                        "link": "/admin/products/product/",
                    },
                    {
                        "title": "Categories",
                        "icon": "category",
                        "link": "/admin/products/category/",
                    },
                    {
                        "title": "Stock Levels",
                        "icon": "inventory_2",
                        "link": "/admin/inventory/stock/",
                    },
                    {
                        "title": "Warehouses",
                        "icon": "warehouse",
                        "link": "/admin/inventory/warehouse/",
                    },
                    {
                        "title": "Stock Movements",
                        "icon": "swap_horiz",
                        "link": "/admin/inventory/stockmovement/",
                    },
                ],
            },
            {
                "title": "Purchasing",
                "separator": True,
                "items": [
                    {
                        "title": "Suppliers",
                        "icon": "local_shipping",
                        "link": "/admin/suppliers/supplier/",
                    },
                    {
                        "title": "Purchase Orders",
                        "icon": "receipt_long",
                        "link": "/admin/orders/purchaseorder/",
                    },
                ],
            },
            {
                "title": "Sales",
                "separator": True,
                "items": [
                    {
                        "title": "Customers",
                        "icon": "people",
                        "link": "/admin/orders/customer/",
                    },
                    {
                        "title": "Sales Orders",
                        "icon": "point_of_sale",
                        "link": "/admin/orders/salesorder/",
                    },
                ],
            },
        ],
    },
}

# =============================================================================
# django-import-export Configuration
# =============================================================================
IMPORT_EXPORT_IMPORT_PERMISSION_CODE = "add"
IMPORT_EXPORT_EXPORT_PERMISSION_CODE = "change"

# =============================================================================
# Logging Configuration
# =============================================================================
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "WARNING",
    },
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
        "orders": {
            "handlers": ["console"],
            "level": "DEBUG",
            "propagate": False,
        },
    },
}
