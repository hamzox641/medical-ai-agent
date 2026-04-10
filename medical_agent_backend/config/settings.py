import os
from pathlib import Path
import environ

# Build paths
BASE_DIR = Path(__file__).resolve().parent.parent
# Project root (where manage.py is located)
PROJECT_ROOT = BASE_DIR.parent

# Environment variables
env = environ.Env()
# Essayer de lire le fichier .env, mais ne pas échouer s'il n'existe pas
# Look for .env at project root (where manage.py is) first, then in BASE_DIR
env_file = os.path.join(PROJECT_ROOT, '.env')
if not os.path.exists(env_file):
    env_file = os.path.join(BASE_DIR, '.env')
if os.path.exists(env_file):
    environ.Env.read_env(env_file)

# SECURITY
SECRET_KEY = env('SECRET_KEY', default='django-insecure-change-this-in-production-!@#$%^&*()')
DEBUG = env.bool('DEBUG', default=True)
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=['localhost', '127.0.0.1'])

# APPLICATIONS
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third party
    'rest_framework',
    'corsheaders',
    
    # Local apps
    'apps.core.apps.CoreConfig',
    'apps.ai_engine.apps.AiEngineConfig',
    'apps.api.apps.ApiConfig',
    'apps.rag_system.apps.RagSystemConfig',
    'apps.llm_service.apps.LLMServiceConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'apps.api.middleware.request_logger.RequestLoggerMiddleware',  # Request logging
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'medical_agent_backend.config.urls'

# DATABASE
# Utiliser SQLite par défaut si les variables d'environnement ne sont pas définies
# Si PostgreSQL est configuré mais non disponible, utiliser SQLite pour le développement
db_engine = env('DB_ENGINE', default='django.db.backends.sqlite3')
db_host = env('DB_HOST', default='')
db_name = env('DB_NAME', default='')
use_sqlite_fallback = env.bool('USE_SQLITE_FALLBACK', default=False)

# Si PostgreSQL est configuré mais HOST ou NAME est vide, utiliser SQLite
if db_engine == 'django.db.backends.postgresql' and (not db_host or not db_name):
    db_engine = 'django.db.backends.sqlite3'

# Si USE_SQLITE_FALLBACK est True, forcer SQLite (utile si PostgreSQL n'est pas disponible)
# En mode DEBUG, utiliser SQLite par défaut sauf si USE_POSTGRESQL=True est explicitement défini
if use_sqlite_fallback or (DEBUG and not env.bool('USE_POSTGRESQL', default=False)):
    if db_engine == 'django.db.backends.postgresql':
        db_engine = 'django.db.backends.sqlite3'

# Configuration de la base de données
if db_engine == 'django.db.backends.sqlite3':
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': db_engine,
            'NAME': db_name,
            'USER': env('DB_USER', default=''),
            'PASSWORD': env('DB_PASSWORD', default=''),
            'HOST': db_host,
            'PORT': env('DB_PORT', default=''),
        }
    }

# REST FRAMEWORK
REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
        'rest_framework.parsers.MultiPartParser',
        'rest_framework.parsers.FileUploadParser',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour'
    }
}

# CORS
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",  # React dev server
    "http://localhost:8000",
]

# MEDIA & STATIC
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# AI MODELS CONFIG
AI_CONFIG = {
    'MODELS_PATH': env('AI_MODELS_PATH', default=os.path.join(BASE_DIR, 'ai_models')),
    'ENABLE_GPU': env.bool('ENABLE_GPU', default=True),
    'BATCH_SIZE': 4,
    'MAX_IMAGE_SIZE': 1024,
}

# HYBRID VISION SYSTEM CONFIG
HYBRID_VISION_CONFIG = {
    'XRV_MODEL': 'densenet121-res224-all',
    'MONAI_INPUT_SIZE': 512,
    'XRV_INPUT_SIZE': 224,
    'SEGMENTATION_THRESHOLD': 0.5,
    'MIN_NODULE_AREA': 50,
    'RESULTS_DIR': os.path.join(MEDIA_ROOT, 'results'),
}

# CELERY (optionnel - seulement si Redis est configuré)
CELERY_BROKER_URL = env('REDIS_URL', default='redis://localhost:6379/0')
CELERY_RESULT_BACKEND = env('REDIS_URL', default='redis://localhost:6379/0')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'

# LOGGING
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'django.log'),
            'formatter': 'verbose',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
}
# ═══════════════════════════════════════════════════════════════
# AJOUTER À LA FIN DE settings.py
# ═══════════════════════════════════════════════════════════════

# TEMPLATES (obligatoire pour Django)
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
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

# WSGI APPLICATION
WSGI_APPLICATION = 'medical_agent_backend.config.wsgi.application'

# PASSWORD VALIDATION
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# INTERNATIONALIZATION
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Casablanca'  # Ou 'UTC'
USE_I18N = True
USE_TZ = True

# DEFAULT PRIMARY KEY
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# FILE UPLOAD
FILE_UPLOAD_MAX_MEMORY_SIZE = 104857600  # 100 MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 104857600  # 100 MB

# CRÉER DOSSIERS SI N'EXISTENT PAS
os.makedirs(os.path.join(BASE_DIR, 'logs'), exist_ok=True)
os.makedirs(MEDIA_ROOT, exist_ok=True)
os.makedirs(STATIC_ROOT, exist_ok=True)
# Dossiers pour le système de vision hybride
os.makedirs(os.path.join(MEDIA_ROOT, 'results'), exist_ok=True)
os.makedirs(os.path.join(MEDIA_ROOT, 'uploads', 'dicom'), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, 'sample_images'), exist_ok=True)

# LLM SERVICE CONFIG
ANTHROPIC_API_KEY = env('ANTHROPIC_API_KEY', default=None)
OPENAI_API_KEY = env('OPENAI_API_KEY', default=None)
GOOGLE_API_KEY = env('GOOGLE_API_KEY', default=None)
LLM_PROVIDER = env("LLM_PROVIDER", default="openai")
LLM_TEMPERATURE = env.float("LLM_TEMPERATURE", default=0.2)
LLM_MAX_TOKENS = env.int("LLM_MAX_TOKENS", default=1500)
OPENAI_MODEL = env("OPENAI_MODEL", default="gpt-4o-mini")
ANTHROPIC_MODEL = env("ANTHROPIC_MODEL", default="claude-3-5-sonnet-20240620")
GEMINI_MODEL = env("GEMINI_MODEL", default="gemini-2.0-flash")
RAG_COLLECTION_NAME = env("RAG_COLLECTION_NAME", default="medical_guidelines")
RAG_TOP_K = env.int("RAG_TOP_K", default=3)
RAG_CHUNK_SIZE = env.int("RAG_CHUNK_SIZE", default=1000)
RAG_CHUNK_OVERLAP = env.int("RAG_CHUNK_OVERLAP", default=200)
RAG_DATA_DIR = env(
    "RAG_DATA_DIR",
    default=os.path.join(BASE_DIR, "apps", "rag_system", "data", "medical_guidelines"),
)
RAG_EMBEDDINGS_DIR = env(
    "RAG_EMBEDDINGS_DIR",
    default=os.path.join(BASE_DIR, "apps", "rag_system", "data", "embeddings"),
)
