from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")

DEBUG = os.getenv("DEBUG", "True") == "True"

ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")


# ─────────────────────────────────────────
#  APPLICATIONS
# ─────────────────────────────────────────

INSTALLED_APPS = [
    # Django Unfold must come before django.contrib.admin
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Our app
    "analytics",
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

ROOT_URLCONF = "config.urls"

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
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# ─────────────────────────────────────────
#  DATABASE
# ─────────────────────────────────────────

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DB_NAME", "sports_analytics"),
        "USER": os.getenv("DB_USER", "postgres"),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": os.getenv("DB_HOST", "127.0.0.1"),
        "PORT": os.getenv("DB_PORT", "5432"),
    }
}


# ─────────────────────────────────────────
#  AUTH & PASSWORDS
# ─────────────────────────────────────────

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# ─────────────────────────────────────────
#  INTERNATIONALISATION
# ─────────────────────────────────────────

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Europe/Madrid"
USE_I18N = True
USE_TZ = True


# ─────────────────────────────────────────
#  STATIC FILES
# ─────────────────────────────────────────

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ─────────────────────────────────────────
#  DJANGO UNFOLD CONFIGURATION
# ─────────────────────────────────────────

UNFOLD = {
    "SITE_TITLE": "Sports Analytics",
    "SITE_HEADER": "Sports Analytics Admin",
    "SITE_SUBHEADER": "IE University — Group 3",
    "SITE_URL": "/",
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": "Core",
                "items": [
                    {"title": "Seasons",      "icon": "calendar_month",  "link": "/admin/analytics/season/"},
                    {"title": "Competitions", "icon": "emoji_events",    "link": "/admin/analytics/competition/"},
                    {"title": "Teams",        "icon": "groups",          "link": "/admin/analytics/team/"},
                    {"title": "Players",      "icon": "person",          "link": "/admin/analytics/player/"},
                ],
            },
            {
                "title": "Games",
                "items": [
                    {"title": "Games",            "icon": "sports_basketball", "link": "/admin/analytics/game/"},
                    {"title": "Player Game Stats", "icon": "bar_chart",         "link": "/admin/analytics/playergamestats/"},
                    {"title": "Team Game Stats",   "icon": "leaderboard",       "link": "/admin/analytics/gameteamstats/"},
                    {"title": "Shot Events",       "icon": "gps_fixed",         "link": "/admin/analytics/shotevent/"},
                    {"title": "Lineups",           "icon": "view_list",         "link": "/admin/analytics/lineup/"},
                ],
            },
            {
                "title": "Practice",
                "items": [
                    {"title": "Sessions",    "icon": "fitness_center",  "link": "/admin/analytics/practicesession/"},
                    {"title": "Attendance",  "icon": "how_to_reg",      "link": "/admin/analytics/practiceattendance/"},
                    {"title": "Drills",      "icon": "sports",          "link": "/admin/analytics/drill/"},
                ],
            },
            {
                "title": "Medical",
                "items": [
                    {"title": "Injuries", "icon": "medical_services", "link": "/admin/analytics/injury/"},
                ],
            },
            {
                "title": "Admin",
                "items": [
                    {"title": "Users",  "icon": "manage_accounts", "link": "/admin/auth/user/"},
                    {"title": "Groups", "icon": "group_work",       "link": "/admin/auth/group/"},
                ],
            },
        ],
    },
}
