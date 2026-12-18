import os
import sys
from datetime import timedelta

from celery.schedules import crontab

TESTING = "test" in sys.argv

# Build paths inside the project like this: os.path.join(BASE_DIR, ...)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "{{ openwisp2_secret_key }}"

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

ALLOWED_HOSTS = [
    "{{ inventory_hostname }}",
{% for host in openwisp2_allowed_hosts %}
    "{{ host }}",
{% endfor %}
]

# Application definition

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "django.contrib.gis",
    # all-auth
    "django.contrib.sites",
    # overrides allauth templates
    # must precede allauth
    "openwisp_users.accounts",
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "django_extensions",
    # openwisp2 modules
    "openwisp_users",
    "openwisp_controller.pki",
    "openwisp_controller.config",
    "openwisp_controller.geo",
    "openwisp_controller.connection",
{% if openwisp2_controller_subnet_division %}
    "openwisp_controller.subnet_division",
{% endif %}
{% if openwisp2_monitoring %}
    "openwisp_monitoring.monitoring",
    "openwisp_monitoring.device",
    "openwisp_monitoring.check",
    "nested_admin",
{% endif %}
    "openwisp_notifications",
    "flat_json_widget",
{% if openwisp2_network_topology %}
    "openwisp_network_topology",
{% endif %}
{% if openwisp2_firmware_upgrader %}
    "openwisp_firmware_upgrader",
{% endif %}
    "openwisp_ipam",
{% if openwisp2_radius %}
    "dj_rest_auth",
    "dj_rest_auth.registration",
    "openwisp_radius",
{% endif %}
    # openwisp2 admin theme
    # (must be loaded here)
    "openwisp_utils.admin_theme",
{% if openwisp2_usage_metric_collection is not false %}
    "openwisp_utils.metric_collection",
{% endif %}
    "admin_auto_filters",
    # admin
    "django.contrib.admin",
    "django.forms",
{% if openwisp2_webshell %}
    # Web Shell extends the device admin after admin autodiscovery.
    "openwisp_webshell",
{% endif %}
    # other dependencies
    "sortedm2m",
    "reversion",
    "leaflet",
    "rest_framework",
    "rest_framework_gis",
    "rest_framework.authtoken",
    "django_filters",
{% if openwisp2_firmware_upgrader or openwisp2_radius %}
    "private_storage",
{% endif %}
    "drf_yasg",
    "channels",
    "pipeline",
    "import_export",
{% for app in openwisp2_extra_django_apps %}
    "{{ app }}",
{% endfor %}
{% if openwisp2_sentry.get("dsn") %}
    "raven.contrib.django.raven_compat",
{% endif %}
{% if openwisp2_email_backend == "djcelery_email.backends.CeleryEmailBackend"%}
    "djcelery_email",
{% endif %}
]

EXTENDED_APPS = [
    "django_x509",
    "django_loci",
]

{% if openwisp2_firmware_upgrader or openwisp2_radius %}
PRIVATE_STORAGE_ROOT = os.path.join(BASE_DIR, "private")
{% endif %}

{% if openwisp2_firmware_upgrader %}
OPENWISP_FIRMWARE_UPGRADER_MAX_FILE_SIZE = {{ openwisp2_firmware_upgrader_max_file_size }}
{% endif %}

AUTH_USER_MODEL = "openwisp_users.User"
SITE_ID = 1
LOGIN_REDIRECT_URL = "admin:index"
ACCOUNT_LOGOUT_REDIRECT_URL = LOGIN_REDIRECT_URL
ACCOUNT_EMAIL_CONFIRMATION_ANONYMOUS_REDIRECT_URL = "email_confirmation_success"
ACCOUNT_EMAIL_CONFIRMATION_AUTHENTICATED_REDIRECT_URL = "email_confirmation_success"

STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
    "openwisp_utils.staticfiles.DependencyFinder",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
{% if openwisp2_internationalization %}
    "django.middleware.locale.LocaleMiddleware",
{% endif %}
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
{% if openwisp2_radius %}
    "sesame.middleware.AuthenticationMiddleware",
{% endif %}
    "django.contrib.messages.middleware.MessageMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
{% if openwisp2_users_user_password_expiration or openwisp2_users_staff_user_password_expiration %}
    "openwisp_users.middleware.PasswordExpirationMiddleware",
{% endif %}
    "pipeline.middleware.MinifyHTMLMiddleware",
]

AUTHENTICATION_BACKENDS = [
    "openwisp_users.backends.UsersAuthenticationBackend",
]

{% if openwisp2_radius %}
OPENWISP_RADIUS_FREERADIUS_ALLOWED_HOSTS = {{ openwisp2_radius_allowed_hosts }}
REST_AUTH = {
    "SESSION_LOGIN": False,
    "PASSWORD_RESET_SERIALIZER": "openwisp_radius.api.serializers.PasswordResetSerializer",
    "REGISTER_SERIALIZER": "openwisp_radius.api.serializers.RegisterSerializer",
}

# SMS settings
OPENWISP_RADIUS_SMS_TOKEN_MAX_IP_DAILY = {{ openwisp2_radius_sms_token_max_ip_daily }}
{% if openwisp2_radius_unverify_inactive_users %}
OPENWISP_RADIUS_UNVERIFY_INACTIVE_USERS = {{ openwisp2_radius_unverify_inactive_users }}
{% endif %}
{% if openwisp2_radius_delete_inactive_users %}
OPENWISP_RADIUS_DELETE_INACTIVE_USERS = {{ openwisp2_radius_delete_inactive_users }}
{% endif %}
SENDSMS_BACKEND = "{{ openwisp2_radius_sms_backend }}"

# django-sesame configuration for magic sign-in links.
# Refer https://github.com/aaugustin/django-sesame#django-sesame.
AUTHENTICATION_BACKENDS += [
    "sesame.backends.ModelBackend",
]
SESAME_MAX_AGE = {{ openwisp2_django_sesame_max_age }}
{% endif %}

ROOT_URLCONF = "openwisp2.urls"
OPENWISP_USERS_AUTH_API = {{ openwisp2_users_auth_api }}
{% if openwisp2_users_user_password_expiration %}
OPENWISP_USERS_USER_PASSWORD_EXPIRATION = {{ openwisp2_users_user_password_expiration }}
{% endif %}
{% if openwisp2_users_staff_user_password_expiration %}
OPENWISP_USERS_STAFF_USER_PASSWORD_EXPIRATION = {{ openwisp2_users_staff_user_password_expiration }}
{% endif %}


CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": [
                {
                    "host": "{{ openwisp2_redis_host }}",
                    "port": {{ openwisp2_redis_port }},
                    "db": 2,
                    # redis-py 8.0.0 changed the default timeout of socket
                    # operations to 5 seconds, which breaks django-channels,
                    # hence we need to explicitly remove the timeout.
                    "socket_timeout": None,
                },
            ],
            "group_expiry": {{ openwisp2_daphne_websocket_timeout }},
        },
    },
}
ASGI_APPLICATION = "openwisp2.routing.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [os.path.join(BASE_DIR, "templates")],
        "OPTIONS": {
            "loaders": [
                (
                    "django.template.loaders.cached.Loader",
                    [
                        "django.template.loaders.filesystem.Loader",
                        "django.template.loaders.app_directories.Loader",
                        "openwisp_utils.loaders.DependencyLoader",
                    ],
                ),
            ],
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "openwisp_utils.admin_theme.context_processor.menu_items",
                "openwisp_utils.admin_theme.context_processor.admin_theme_settings",
                "openwisp_notifications.context_processors.notification_api_settings",
            ],
        },
    },
]

# Run celery in eager mode using in-memory broker while running tests
if not TESTING:
    CELERY_TASK_ACKS_LATE = {{ openwisp2_celery_task_acks_late }}
    CELERY_BROKER_URL = "{{ openwisp2_celery_broker_url }}"
else:
    CELERY_TASK_ALWAYS_EAGER = True
    CELERY_TASK_EAGER_PROPAGATES = True
    CELERY_BROKER_URL = "memory://"

# Workaround for stalled migrate command
CELERY_BROKER_TRANSPORT_OPTIONS = {
    "max_retries": {{ openwisp2_celery_broker_max_tries }},
}

CELERY_BEAT_SCHEDULE = {
{% if openwisp2_users_user_password_expiration or openwisp2_users_staff_user_password_expiration %}
    "password_expiry_email": {
        "task": "openwisp_users.tasks.password_expiration_email",
        "schedule": crontab(**{ {{ cron_password_expiration_email }} }),
    },
{% endif %}
    "deactivate_expired_users": {
        "task": "openwisp_users.tasks.deactivate_expired_users",
        "schedule": crontab(**{ {{ cron_deactivate_expired_users }} }),
    },
    "expiration_reminder_email": {
        "task": "openwisp_users.tasks.expiration_reminder_email",
        "schedule": crontab(**{ {{ cron_expiration_reminder_email }} }),
    },
{% if openwisp2_notifications_delete_old_notifications %}
    "delete_old_notifications": {
        "task": "openwisp_notifications.tasks.delete_old_notifications",
        "schedule": crontab(**{ {{ cron_delete_old_notifications }} }),
        "args": ({{ openwisp2_notifications_delete_old_notifications }},),
    },
{% endif %}
{% if openwisp2_monitoring and openwisp2_monitoring_periodic_tasks %}
    "run_checks": {
        "task": "openwisp_monitoring.check.tasks.run_checks",
        "schedule": timedelta(minutes=5),
    },
{% endif %}
{% if openwisp2_firmware_upgrader and openwisp2_firmware_upgrader_periodic_tasks %}
    "check_pending_upgrades": {
        "task": "openwisp_firmware_upgrader.tasks.check_pending_upgrades",
        "schedule": timedelta(minutes={{ openwisp2_firmware_upgrader_check_pending_frequency }}),
    },
    "send_pending_upgrade_reminders": {
        "task": "openwisp_firmware_upgrader.tasks.send_pending_upgrade_reminders",
        "schedule": timedelta(minutes={{ openwisp2_firmware_upgrader_reminder_frequency }}),
    },
    "execute_scheduled_upgrades": {
        "task": "openwisp_firmware_upgrader.tasks.execute_scheduled_upgrades",
        "schedule": timedelta(minutes={{ openwisp2_firmware_upgrader_scheduled_upgrade_frequency }}),
    },
{% endif %}
{% if openwisp2_radius and openwisp2_radius_periodic_tasks %}
    "delete_old_radiusbatch_users": {
        "task": "openwisp_radius.tasks.delete_old_radiusbatch_users",
        "schedule": crontab(**{ {{ cron_delete_old_radiusbatch_users }} }),
        "kwargs": {
            "older_than_days": {{ openwisp2_radius_delete_old_radiusbatch_users }}
        },
        "relative": True,
    },
    "cleanup_stale_radacct": {
        "task": "openwisp_radius.tasks.cleanup_stale_radacct",
        "schedule": crontab(**{ {{ cron_cleanup_stale_radacct }} }),
        "args": [{{ openwisp2_radius_cleanup_stale_radacct }}],
        "relative": True,
    },
    "delete_old_postauth": {
        "task": "openwisp_radius.tasks.delete_old_postauth",
        "schedule": crontab(**{ {{ cron_delete_old_postauth }} }),
        "args": [{{ openwisp2_radius_delete_old_postauth }}],
        "relative": True,
    },
{% if openwisp2_radius_delete_old_radacct %}
    "delete_old_radacct": {
        "task": "openwisp_radius.tasks.delete_old_radacct",
        "schedule": crontab(**{ {{ cron_delete_old_radacct }} }),
        "args": [{{ openwisp2_radius_delete_old_radacct }}],
        "relative": True,
    },
{% endif %}
{% if openwisp2_radius_unverify_inactive_users %}
    "unverify_inactive_users": {
        "task": "openwisp_radius.tasks.unverify_inactive_users",
        "schedule": crontab(**{ {{ cron_unverify_inactive_users }} }),
        "relative": True,
    },
{% endif %}
{% if openwisp2_radius_delete_inactive_users %}
    "delete_inactive_users": {
        "task": "openwisp_radius.tasks.delete_inactive_users",
        "schedule": crontab(**{ {{ cron_delete_inactive_users }} }),
        "relative": True,
    },
{% endif %}
{% endif %}
{% if openwisp2_usage_metric_collection and openwisp2_usage_metric_collection_periodic_tasks %}
    "send_usage_metrics": {
        "task": "openwisp_utils.metric_collection.tasks.send_usage_metrics",
        "schedule": timedelta(days=1),
    },
{% endif %}
}

{% if openwisp2_controller_whois_geoip_account and openwisp2_controller_whois_geoip_key %}
OPENWISP_CONTROLLER_WHOIS_GEOIP_ACCOUNT = "{{ openwisp2_controller_whois_geoip_account }}"
OPENWISP_CONTROLLER_WHOIS_GEOIP_KEY = "{{ openwisp2_controller_whois_geoip_key }}"
OPENWISP_CONTROLLER_WHOIS_ENABLED = True
OPENWISP_CONTROLLER_ESTIMATED_LOCATION_ENABLED = {{ openwisp2_controller_estimated_location_enabled }}

CELERY_BEAT_SCHEDULE.update({
    "cleanup_unreferenced_whois_records": {
        "task": "openwisp_controller.config.whois.tasks.cleanup_unreferenced_whois_records",
        "schedule": crontab(hour=2, minute=0),
    },
})
{% endif %}

{% if openwisp2_celery_task_routes_defaults %}
CELERY_TASK_ROUTES = {
{% if openwisp2_celery_network %}
    # network operations, executed in the "network" queue
    "openwisp_controller.connection.tasks.*": {"queue": "network"},
{% endif %}
{% if openwisp2_monitoring and openwisp2_celery_monitoring %}
    # monitoring checks are executed in a dedicated "monitoring" queue
    "openwisp_monitoring.check.tasks.perform_check": {"queue": "monitoring"},
    "openwisp_monitoring.monitoring.tasks.migrate_timeseries_database": {
        "queue": "monitoring"
    },
{% endif %}
{% if openwisp2_firmware_upgrader and openwisp2_celery_firmware_upgrader %}
    # firmware upgrade operations, executed in the "firmware_upgrader" queue
    "openwisp_firmware_upgrader.tasks.upgrade_firmware": {"queue": "firmware_upgrader"},
    "openwisp_firmware_upgrader.tasks.batch_upgrade_operation": {
        "queue": "firmware_upgrader"
    },
{% endif %}
    # all other tasks are routed to the default queue (named "celery")
}
{% endif %}

# FOR DJANGO REDIS
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "{{ openwisp2_redis_cache_url }}",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
    },
    "sessions": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "{{ openwisp2_redis_sessions_url }}",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
    },
}

SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "sessions"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

FORM_RENDERER = "django.forms.renderers.TemplatesSetting"

WSGI_APPLICATION = "openwisp2.wsgi.application"

# Database
# https://docs.djangoproject.com/en/1.9/ref/settings/#databases

DATABASES = {
    "default": {
        "ENGINE": "{{ openwisp2_database.engine }}",
        "NAME": "{{ openwisp2_database.name }}",
{% if openwisp2_database.user is defined and openwisp2_database.user%}
        "USER": "{{ openwisp2_database.user }}",
{% endif %}
{% if openwisp2_database.password is defined and openwisp2_database.password %}
        "PASSWORD": "{{ openwisp2_database.password }}",
{% endif %}
{% if openwisp2_database.host is defined and openwisp2_database.host %}
        "HOST": "{{ openwisp2_database.host }}",
{% endif %}
{% if openwisp2_database.port is defined and openwisp2_database.port %}
        "PORT": "{{ openwisp2_database.port }}",
{% endif %}
{% if openwisp2_database.options is defined and openwisp2_database.options %}
        "OPTIONS": {{ openwisp2_database.options | to_nice_json }},
{% endif %}
    }
}

{% if openwisp2_spatialite_path %}
SPATIALITE_LIBRARY_PATH = "{{ openwisp2_spatialite_path }}"
{% endif %}

# Password validation
# https://docs.djangoproject.com/en/1.9/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
    {"NAME": "openwisp_users.password_validation.PasswordReuseValidator"},
]

# Internationalization
# https://docs.djangoproject.com/en/1.9/topics/i18n/

LANGUAGE_CODE = "{{ openwisp2_language_code }}"
TIME_ZONE = "{{ openwisp2_time_zone }}"
CELERY_TIMEZONE = TIME_ZONE

{% if openwisp2_internationalization %}
USE_I18N = True
{% endif %}
USE_TZ = True

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/1.9/howto/static-files/

STATICFILES_DIRS = [os.path.join(BASE_DIR, "static_custom")]
STATIC_ROOT = os.path.join(BASE_DIR, "static")
MEDIA_ROOT = os.path.join(BASE_DIR, "media")
STATIC_URL = "/static/"
MEDIA_URL = "/media/"

{% if openwisp2_context %}
NETJSONCONFIG_CONTEXT = {{ openwisp2_context | to_nice_json }}
{% endif %}

# django x509 settings
DJANGO_X509_DEFAULT_CERT_VALIDITY = {{ openwisp2_default_cert_validity }}
DJANGO_X509_DEFAULT_CA_VALIDITY = {{ openwisp2_default_ca_validity }}

{% if openwisp2_leaflet_config %}
LEAFLET_CONFIG = {{ openwisp2_leaflet_config | to_nice_json }}
{% else %}
LEAFLET_CONFIG = {}
{% endif %}
# always disable RESET_VIEW button
LEAFLET_CONFIG["RESET_VIEW"] = False

# Set default email
DEFAULT_FROM_EMAIL = "{{ openwisp2_default_from_email }}"
EMAIL_BACKEND = "{{ openwisp2_email_backend }}"
EMAIL_TIMEOUT = {{ openwisp2_email_timeout }}
# See http://docs.djangoproject.com/en/dev/topics/logging for
# more details on how to customize your logging configuration.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {
        "require_debug_false": {
            "()": "django.utils.log.RequireDebugFalse",
        },
        "require_debug_true": {
            "()": "django.utils.log.RequireDebugTrue",
        },
    },
    "formatters": {
        "simple": {"format": "[%(levelname)s] %(message)s"},
        "verbose": {
            "format": "[%(levelname)s %(asctime)s] module: %(module)s, process: %(process)d, thread: %(thread)d\n%(message)s\n"
        },
    },
    "handlers": {
        "console": {
            "level": "DEBUG",
            "class": "logging.StreamHandler",
            "filters": ["require_debug_true"],
            "formatter": "simple",
        },
        "mail_admins": {
            "level": "ERROR",
            "filters": ["require_debug_false"],
            "class": "django.utils.log.AdminEmailHandler",
        },
        "main_log": {
            "level": "INFO",
            "class": "logging.handlers.RotatingFileHandler",
            "filename": os.path.join(BASE_DIR, "log/openwisp2.log"),
            "maxBytes": 15728640,
            "backupCount": 3,
            "formatter": "verbose",
        },
        "null": {
            "level": "DEBUG",
            "class": "logging.NullHandler",
        },
{% if openwisp2_sentry.get("dsn") %}
        "sentry": {
            "level": "ERROR",
            "class": "raven.contrib.django.raven_compat.handlers.SentryHandler",
            "filters": ["require_debug_false"],
        },
{% endif %}
    },
    "root": {
        "level": "INFO",
        "handlers": [
            "main_log",
            "console",
            "mail_admins",
{% if openwisp2_sentry.get("dsn") %}
            "sentry",
{% endif %}
        ],
    },
    "loggers": {
        "django.security.DisallowedHost": {
            "handlers": ["main_log"],
            "propagate": False,
        }
    },
}

# HTML minification with django pipeline
PIPELINE = {"PIPELINE_ENABLED": True}
# static files minification and invalidation with django-compress-staticfiles
STORAGES = {
    "staticfiles": {
        "BACKEND": "openwisp_utils.storage.CompressStaticFilesStorage",
    },
}

{% if openwisp2_sentry.get("dsn") %}
RAVEN_CONFIG = {{ openwisp2_sentry | to_nice_json }}
{% endif %}

{% if openwisp2_monitoring %}
TIMESERIES_DATABASE = {
    "BACKEND": "{{ openwisp2_timeseries_database.backend }}",
    "USER": "{{ openwisp2_timeseries_database.user }}",
    "PASSWORD": "{{ openwisp2_timeseries_database.password }}",
    "NAME": "{{ openwisp2_timeseries_database.name }}",
    "HOST": "{{ openwisp2_timeseries_database.host }}",
    "PORT": "{{ openwisp2_timeseries_database.port }}",
}
OPENWISP_MONITORING_DEFAULT_RETENTION_POLICY = (
    "{{ openwisp2_monitoring_default_retention_policy }}"
)
{% endif %}

{% for setting, value in openwisp2_extra_django_settings.items() %}
{{ setting }} = {% if value is string %}"{{ value }}"{% else %}{{ value }}{% endif %}
{% endfor %}

{% for instruction in openwisp2_extra_django_settings_instructions %}
{{ instruction }}
{% endfor %}

{% if openwisp2_django_cors.enabled %}
# CORS configuration
INSTALLED_APPS.append("corsheaders")
MIDDLEWARE.insert(
    MIDDLEWARE.index("django.middleware.common.CommonMiddleware"),
    "corsheaders.middleware.CorsMiddleware",
)
CORS_ALLOWED_ORIGINS = {{ openwisp2_django_cors.get("allowed_origins_list", []) }}
{% endif %}

TEST_RUNNER = "openwisp_utils.metric_collection.tests.runner.MockRequestPostRunner"
SECURE_REFERRER_POLICY = "strict-origin"
