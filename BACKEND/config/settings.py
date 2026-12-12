from pathlib import Path
import os
import dj_database_url
from dotenv import load_dotenv
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

DEBUG = os.environ.get("DEBUG", "False") == "True"

# SimpleJWT signs tokens with this key, so a known key means anyone can forge a
# login. Production must set its own; the throwaway fallback only works with
# DEBUG on.
SECRET_KEY = os.environ.get("SECRET_KEY") or ("django-insecure-local-development-only" if DEBUG else "")
if not SECRET_KEY:
    from django.core.exceptions import ImproperlyConfigured

    raise ImproperlyConfigured("Set the SECRET_KEY environment variable (or DEBUG=True for local development).")

ALLOWED_HOSTS = ["*"]

CSRF_TRUSTED_ORIGINS = [
    "https://headzup-barbershop-website-production.up.railway.app",
    "https://headzup-barbershop-website.vercel.app",
    "https://api.headzupp.com",
    "https://headzupp.com",
    "https://www.headzupp.com",
]

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    "core",
    "rest_framework",
    "corsheaders",
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

DATABASE_URL = os.environ.get("DATABASE_URL")
if DATABASE_URL:
    DATABASES["default"] = dj_database_url.parse(DATABASE_URL, conn_max_age=600)
else:
    # WARNING: SQLite is only for local development — data is lost on every deploy
    import sys
    if "runserver" not in sys.argv:
        print("WARNING: DATABASE_URL not set — using SQLite. Data will not persist!")
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME":   BASE_DIR / "db.sqlite3",
        }
    }

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ),
    'EXCEPTION_HANDLER': 'core.utils.custom_exception_handler',
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        # Per signed-in user, or per IP when signed out. 100/day was low
        # enough for one barber's dashboard, or a phone carrier's shared IP,
        # to hit it.
        'user': '3000/day',
        # Account recovery (security questions), per IP.
        'recovery': '10/hour',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'America/Chicago'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_STORAGE = 'whitenoise.storage.CompressedStaticFilesStorage'

# Whitenoise — serve static files directly, no manifest required
WHITENOISE_USE_FINDERS = True
WHITENOISE_AUTOREFRESH = True

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "https://headzup-barbershop-website.vercel.app",
    "https://headzupp.com",
    "https://www.headzupp.com",
]
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOW_METHODS = [
    "DELETE", "GET", "OPTIONS", "PATCH", "POST", "PUT",
]
CORS_ALLOW_HEADERS = [
    "accept", "accept-encoding", "authorization",
    "content-type", "dnt", "origin", "user-agent",
    "x-csrftoken", "x-requested-with",
]

STRIPE_SECRET_KEY        = os.environ.get("STRIPE_SECRET_KEY", "")
STRIPE_CONNECT_CLIENT_ID = os.environ.get("STRIPE_CONNECT_CLIENT_ID", "")
STRIPE_WEBHOOK_SECRET    = os.environ.get("STRIPE_WEBHOOK_SECRET", "")
STRIPE_PUBLISHABLE_KEY = os.environ.get("STRIPE_PUBLISHABLE_KEY", "")

# Card payments through Stripe. The shop takes cash and Cash App only for now,
# so checkout is refused unless this is "on". The Stripe code stays in place:
# set ONLINE_PAYMENTS=on here and NEXT_PUBLIC_ONLINE_PAYMENTS=on on the
# frontend to bring deposits back.
ONLINE_PAYMENTS = os.environ.get("ONLINE_PAYMENTS", "off").strip().lower() == "on"

FRONTEND_URL = os.environ.get("FRONTEND_URL", "https://headzupp.com")
BACKEND_URL  = os.environ.get("BACKEND_URL",  "https://api.headzupp.com")

# ── Email — HTTPS APIs only (Railway blocks SMTP below its Pro plan) ──────────
# Resend is used when RESEND_API_KEY is set; SendGrid is the fallback.
RESEND_API_KEY     = os.environ.get("RESEND_API_KEY", "")
# The domain verified in Resend. Mail is always sent from an address on it.
EMAIL_DOMAIN       = os.environ.get("EMAIL_DOMAIN", "headzupp.com")
# Where a client's "Reply" goes: an inbox someone reads.
EMAIL_REPLY_TO     = os.environ.get("EMAIL_REPLY_TO", "headzupbarbershop@headzupp.com")
# Bottom of every email. Keep the phone in step with FRONTEND/frontend/lib/shop.js.
EMAIL_FOOTER       = os.environ.get(
    "EMAIL_FOOTER", "HEADZ UP Barbershop · 2509 W 4th St, Hattiesburg, MS 39401 · (601) 878-1747"
)
SENDGRID_API_KEY   = os.environ.get("SENDGRID_API_KEY", "")
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "HEADZ UP <bookings@headzupp.com>")
EMAIL_BACKEND      = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST         = "smtp.sendgrid.net"
EMAIL_PORT         = 465
EMAIL_USE_SSL      = True
EMAIL_USE_TLS      = False
EMAIL_HOST_USER    = "apikey"
EMAIL_HOST_PASSWORD = SENDGRID_API_KEY

VAPID_PUBLIC_KEY  = os.environ.get("VAPID_PUBLIC_KEY", "")
VAPID_PRIVATE_KEY = os.environ.get("VAPID_PRIVATE_KEY", "")
VAPID_CLAIM_EMAIL = os.environ.get("VAPID_CLAIM_EMAIL", "")

# ── Barber invite code (required to create a barber account) ─────────────────
# No default: an empty code turns barber sign-up off rather than opening it.
BARBER_INVITE_CODE = os.environ.get("BARBER_INVITE_CODE", "").strip()

# Twilio SMS
TWILIO_ACCOUNT_SID  = os.environ.get("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN   = os.environ.get("TWILIO_AUTH_TOKEN",  "")
TWILIO_FROM_NUMBER  = os.environ.get("TWILIO_FROM_NUMBER", "")
# Demo mode — while on Twilio trial, all SMS redirect to this verified number.
# Remove this var from Railway when you upgrade to a paid Twilio account.
TWILIO_DEMO_NUMBER  = os.environ.get("TWILIO_DEMO_NUMBER", "")

# ── JWT token lifetimes ───────────────────────────────────────────────────────
from datetime import timedelta
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME":  timedelta(days=1),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=30),
    "ROTATE_REFRESH_TOKENS":  True,   # give a new refresh token on each refresh
    "BLACKLIST_AFTER_ROTATION": False, # keep it simple — no blacklist needed
    "UPDATE_LAST_LOGIN": True,
}
