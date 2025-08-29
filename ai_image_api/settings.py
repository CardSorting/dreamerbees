"""
Django settings for AI Image Generation API

Migrated from Flask with complete feature parity including:
- AI image generation and editing
- Product mockup system
- WooCommerce integration  
- Content safety system
- Queue management
- User credits and subscriptions
"""

import os
import environ
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Environment variables
env = environ.Env(
    DEBUG=(bool, False),
    SECRET_KEY=(str, 'django-insecure-change-in-production'),
    DATABASE_URL=(str, 'sqlite:///db.sqlite3'),
    ALLOWED_HOSTS=(list, ['localhost', '127.0.0.1']),
)

# Read .env file
environ.Env.read_env(BASE_DIR / '.env')

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = env('SECRET_KEY')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = env('DEBUG')

ALLOWED_HOSTS = env.list('ALLOWED_HOSTS')

# Application definition
DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

THIRD_PARTY_APPS = [
    'rest_framework',
    'corsheaders',
    'django_extensions',
]

LOCAL_APPS = [
    'users',
    'images', 
    'mockups',
    'api',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware', 
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'ai_image_api.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'ai_image_api.wsgi.application'
ASGI_APPLICATION = 'ai_image_api.asgi.application'

# Database
# https://docs.djangoproject.com/en/4.2/ref/settings/#databases
DATABASES = {
    'default': env.db()
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Django REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
}

# CORS settings
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000", 
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_ALL_ORIGINS = DEBUG  # Only allow all origins in debug mode

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'django.log',
            'formatter': 'verbose',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'root': {
        'handlers': ['file', 'console'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
            'propagate': False,
        },
        'ai_image_api': {
            'handlers': ['file', 'console'],
            'level': 'DEBUG' if DEBUG else 'INFO',
            'propagate': False,
        },
    },
}

# Celery Configuration (Redis-based)
CELERY_BROKER_URL = env('REDIS_URL', default='redis://localhost:6379/0')
CELERY_RESULT_BACKEND = env('REDIS_URL', default='redis://localhost:6379/0')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json' 
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'

# Cache configuration
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': env('REDIS_URL', default='redis://localhost:6379/1'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}

# AI Image Generation API Configuration
API_CONFIG = {
    # AI Service Keys
    'REPLICATE_API_TOKEN': env('REPLICATE_API_TOKEN', default=''),
    'FAL_API_KEY': env('FAL_KEY', default=''),
    'RUNWARE_API_KEY': env('RUNWARE_API_KEY', default=''),
    
    # Image Generation Settings
    'QWEN_MODEL': env('QWEN_MODEL', default='qwen/qwen-image'),
    'IMAGE_ASPECT_RATIO': env('IMAGE_ASPECT_RATIO', default='16:9'),
    'IMAGE_QUALITY': env('IMAGE_QUALITY', default='high'),
    'IMAGE_OUTPUT_FORMAT': env('IMAGE_OUTPUT_FORMAT', default='webp'),
    
    # WooCommerce Integration
    'WOOCOMMERCE_STORE_URL': env('WOOCOMMERCE_STORE_URL', default=''),
    'WOOCOMMERCE_CONSUMER_KEY': env('WOOCOMMERCE_CONSUMER_KEY', default=''),
    'WOOCOMMERCE_CONSUMER_SECRET': env('WOOCOMMERCE_CONSUMER_SECRET', default=''),
    'WP_USERNAME': env('WP_USERNAME', default=''),
    'WP_APP_PASSWORD': env('WP_APP_PASSWORD', default=''),
}

# Content Safety Settings
CONTENT_SAFETY_SETTINGS = {
    'ENABLE_CONTENT_FILTERING': True,
    'AUTO_SUSPEND_ON_VIOLATIONS': True,
    'VIOLATION_THRESHOLD_MINOR': 5,
    'VIOLATION_THRESHOLD_SEVERE': 3,
    'VIOLATION_THRESHOLD_CRITICAL': 1,
}

# Credit System Settings
CREDIT_SYSTEM_SETTINGS = {
    'TIERS': {
        'free': {'monthly_credits': 10, 'image_cost': 1, 'mockup_cost': 2, 'editing_cost': 1},
        'supporter': {'monthly_credits': 100, 'image_cost': 1, 'mockup_cost': 1, 'editing_cost': 1},
        'supporter_plus': {'monthly_credits': 500, 'image_cost': 1, 'mockup_cost': 1, 'editing_cost': 1},
        'super_supporter': {'monthly_credits': 2000, 'image_cost': 1, 'mockup_cost': 1, 'editing_cost': 1},
    },
    'REFUND_ON_ERROR': True,
}

# Available Product Types for Mockups
AVAILABLE_PRODUCT_TYPES = [
    "shirt", "hoodie", "mug", "phone_case", "notebook", "pinback_button",
    "magnet", "tote_bag", "poster", "sticker", "coasters", "playmat", "instant_film"
]

# Custom User Model
AUTH_USER_MODEL = 'users.User'

# Security Settings
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True