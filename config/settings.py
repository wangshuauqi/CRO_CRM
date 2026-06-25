"""
Django settings for CRO CRM project.
"""
import os
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv('SECRET_KEY', 'change-me-in-production')

DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

ALLOWED_HOSTS = ['*']

# ============================================================
# 应用注册
# ============================================================
INSTALLED_APPS = [
    # Admin UI 现代化 (必须放在 admin 前面)
    'unfold',
    'unfold.contrib.filters',
    'unfold.contrib.forms',
    'unfold.contrib.import_export',

    # Django 内置
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # 第三方
    'rest_framework',
    'corsheaders',
    'django_filters',
    'import_export',
    'django_extensions',   # shell_plus / graph_models(ER图生成)
    'drf_spectacular',     # OpenAPI 3.0 自动文档 + Swagger UI
    # 'ckeditor',      # 待安装
    # 'auditlog',      # 待安装

    # 业务应用
    'crm.apps.CrmConfig',
    'dashboard.apps.DashboardConfig',
    'integration.apps.IntegrationConfig',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # 'auditlog.middleware.AuditlogMiddleware',  # 待安装
]

ROOT_URLCONF = 'config.urls'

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

WSGI_APPLICATION = 'config.wsgi.application'

# ============================================================
# 数据库
# ============================================================
# 默认使用 SQLite 开发，设置 DATABASE_URL 环境变量切换 PostgreSQL
DATABASE_URL = os.getenv('DATABASE_URL', '')
if DATABASE_URL:
    DATABASES = {
        'default': dj_database_url.parse(DATABASE_URL)
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# ============================================================
# 缓存 (开发环境用内存缓存，生产环境用 Redis)
# ============================================================
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
    }
}

# ============================================================
# Celery 任务队列 (需要 Redis，生产环境启用)
# ============================================================
# CELERY_BROKER_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
# CELERY_RESULT_BACKEND = CELERY_BROKER_URL
# CELERY_ACCEPT_CONTENT = ['json']
# CELERY_TASK_SERIALIZER = 'json'

# ============================================================
# 静态文件 & 媒体文件
# ============================================================
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# ============================================================
# Django REST Framework
# ============================================================
REST_FRAMEWORK = {
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

# ============================================================
# DRF Spectacular (OpenAPI 3.0 — Swagger/ReDoc 自动文档)
# ============================================================
SPECTACULAR_SETTINGS = {
    'TITLE': 'CRO CRM API',
    'DESCRIPTION': '赛赋医药临床前CRO业务CRM系统 REST API',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
    'CONTACT': {'name': '赛赋医药 商务中心 & 集团IT'},
}


# ============================================================
# Django Unfold (现代化Admin配置)
# ============================================================
UNFOLD = {
    'SITE_TITLE': 'CRO CRM 系统',
    'SITE_HEADER': 'CRO CRM',
    'SITE_SUBHEADER': '医药CRO行业解决方案',
    'SITE_URL': '/dashboard/workspace/',
    'SITE_SYMBOL': 'dashboard',
    'THEME': 'blue',
    'SIDEBAR': {
        'show_search': True,
        'show_all_applications': True,
        'navigation': [
            {
                'title': '📊 工作台',
                'items': [
                    {'title': 'BD工作台', 'link': '/dashboard/workspace/', 'icon': 'dashboard'},
                    {'title': '数据看板', 'link': '/dashboard/', 'icon': 'bar_chart'},
                    {'title': '商机看板', 'link': '/dashboard/kanban/', 'icon': 'view_kanban'},
                    {'title': 'BD 日历', 'link': '/dashboard/calendar/', 'icon': 'calendar_month'},
                    {'title': 'BD 周报', 'link': '/dashboard/weekly/', 'icon': 'summarize'},
                    {'title': '🤖 AI 智能体', 'link': '/dashboard/ai/', 'icon': 'smart_toy'},
                ]
            },
        ],
    },
}

LOGIN_REDIRECT_URL = '/dashboard/workspace/'
LOGIN_URL = '/admin/login/'

# ============================================================
# 国际化
# ============================================================
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True

# ============================================================
# 安全 (生产环境)
# ============================================================
if not DEBUG:
    CSRF_COOKIE_SECURE = True
    SESSION_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = True

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# 报价单内联表单字段多(每行~20字段×可能上百行)，默认1000不够
DATA_UPLOAD_MAX_NUMBER_FIELDS = 50000
