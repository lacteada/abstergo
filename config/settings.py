"""Settings del Sistema Municipal de Gestión de Atención Ciudadana.

Toda la configuración sale del archivo .env. Ver .env.example.
"""

import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def env(nombre, default=""):
    return os.environ.get(nombre, default)


def env_bool(nombre, default=False):
    return env(nombre, str(default)).strip().lower() in ("1", "true", "yes", "si")


def env_list(nombre, default=""):
    return [valor.strip() for valor in env(nombre, default).split(",") if valor.strip()]


SECRET_KEY = env("SECRET_KEY")
DEBUG = env_bool("DEBUG", True)
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1")

# El TLS termina en el Apache que hace de proxy, así que la petición llega a
# Django por HTTP: sin esta cabecera Django cree que es insegura y el chequeo
# CSRF del navegador falla (y las cookies no se marcan Secure).
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Orígenes de confianza para el CSRF, además del propio host. Se listan en el
# .env, por ejemplo https://18.209.251.129.
CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS")

# --- Seguridad en producción (RNF-005, R9) ---
# Opt-in por entorno: se activa solo con PRODUCCION_SEGURA=1. Requiere que el
# Apache que hace de proxy envíe X-Forwarded-Proto=https (si no, Django cree que
# la petición es http y fuerza https sobre https: bucle de redirección). Se deja
# apagado por defecto para no romper el acceso actual por http.
if env_bool("PRODUCCION_SEGURA", False):
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_CONTENT_TYPE_NOSNIFF = True

# Límite de intentos de login por IP (RNF-003, R9). Solo actúa sin DEBUG.
LOGIN_INTENTOS_MAX = int(env("LOGIN_INTENTOS_MAX", "20"))
LOGIN_INTENTOS_VENTANA = int(env("LOGIN_INTENTOS_VENTANA", "60"))


INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",
    "drf_spectacular",
    "apps.organizacion",
    "apps.cuentas",
    "apps.catalogos",
    "apps.ciudadanos",
    "apps.atenciones",
    "apps.cumplimiento",
    "apps.casos",
    "apps.comunidad",
    "apps.sgr",
    "apps.tubo",
    "apps.panel",
    "apps.iot",
    "apps.api",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.common.ratelimit.LimiteIntentos",
    "apps.cuentas.acceso.ExigirSegundoFactor",
    "apps.cumplimiento.middleware.PeticionActual",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.common.contexto.permisos",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": env("DB_NAME"),
        "USER": env("DB_USER"),
        "PASSWORD": env("DB_PASSWORD"),
        "HOST": env("DB_HOST", "127.0.0.1"),
        "PORT": env("DB_PORT", "3306"),
        "OPTIONS": {
            "charset": "utf8mb4",
            "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}


# Usuario propio: sin username, con el correo como campo de acceso.
AUTH_USER_MODEL = "cuentas.Usuario"


AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": int(env("PASSWORD_MIN_LENGTH", "8"))},
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
    {
        "NAME": "apps.cuentas.validators.RequisitosInstitucionalesValidator",
    },
]


LANGUAGE_CODE = env("LANGUAGE_CODE", "es")
TIME_ZONE = env("TIME_ZONE", "America/Santiago")
USE_I18N = True
USE_TZ = True


STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

# Evidencias (RNF-009): fuera del estático y servidas por permiso.
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
# RNF-017: días que se conserva una evidencia antes de purgarla.
RETENCION_EVIDENCIA_DIAS = int(env("RETENCION_EVIDENCIA_DIAS", "365"))


# MAILERS reemplaza a EMAIL_BACKEND desde Django 6.0. Las OPTIONS se pasan
# como argumentos al backend, y cada backend rechaza las que no conoce, así
# que solo se declaran cuando el backend es el de SMTP.
MAILER_BACKEND = env("MAILER_BACKEND", "django.core.mail.backends.console.EmailBackend")

MAILERS = {"default": {"BACKEND": MAILER_BACKEND}}

if MAILER_BACKEND == "django.core.mail.backends.smtp.EmailBackend":
    MAILERS["default"]["OPTIONS"] = {
        "host": env("EMAIL_HOST"),
        "port": int(env("EMAIL_PORT", "587")),
        "username": env("EMAIL_HOST_USER"),
        "password": env("EMAIL_HOST_PASSWORD"),
        "use_tls": env_bool("EMAIL_USE_TLS", True),
    }

DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "no-reply@muniserena.cl")


# Login y logout del sistema. La app cuentas sirve la pantalla; el Admin
# conserva el suyo, aparte.
LOGIN_URL = "cuentas:login"
LOGIN_REDIRECT_URL = "panel:inicio"
LOGOUT_REDIRECT_URL = "cuentas:login"


# Validez del código OTP, en minutos, y espera mínima entre reenvíos, en
# segundos. Los valores de los diseños del PDF son referenciales.
OTP_EXPIRY_MINUTES = int(env("OTP_EXPIRY_MINUTES", "5"))
OTP_REENVIO_SEGUNDOS = int(env("OTP_REENVIO_SEGUNDOS", "45"))

# Días de vigencia del enlace con que se invita a una cuenta nueva a fijar su
# contraseña. El token usa PASSWORD_RESET_TIMEOUT, así que se mantienen juntos.
INVITACION_DIAS = int(env("INVITACION_DIAS", "3"))
PASSWORD_RESET_TIMEOUT = INVITACION_DIAS * 24 * 60 * 60

# Contraseña inicial que el comando cargar_datos asigna a los usuarios migrados.
USUARIOS_PASSWORD_INICIAL = env("USUARIOS_PASSWORD_INICIAL")


# --- API para el cliente móvil ---

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "apps.api.autenticacion.JWTConSegundoFactor",
        "apps.api.autenticacion.SesionConSegundoFactor",
    ),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": int(env("API_PAGE_SIZE", "20")),
}

SIMPLE_JWT = {
    "TOKEN_OBTAIN_SERIALIZER": "apps.api.autenticacion.TokenConSegundoFactor",
    "TOKEN_REFRESH_SERIALIZER": "apps.api.autenticacion.RenovarConSegundoFactor",
    "CHECK_REVOKE_TOKEN": True,
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=int(env("JWT_ACCESS_MINUTES", "60"))),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=int(env("JWT_REFRESH_DAYS", "7"))),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Abstergo API",
    "DESCRIPTION": "Gestión de atención ciudadana.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

# Llave independiente de SECRET_KEY. Se respalda fuera del repositorio.
MFA_ENCRYPTION_KEY = env("MFA_ENCRYPTION_KEY")

# Token compartido que presenta el NodeMCU en los endpoints `iot/device/`.
# Vacío en desarrollo: los deja abiertos. En producción va en el .env.
IOT_DEVICE_TOKEN = env("IOT_DEVICE_TOKEN")
QUALITY_REPORT_PATH = Path(env("QUALITY_REPORT_PATH", str(BASE_DIR / "var/calidad.json")))
