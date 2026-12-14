from .base import *  # noqa: F403, F401

DEBUG = True

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# WAGTAILADMIN_BASE_URL required for notification emails (BASE_URL은 Wagtail 5.0부터 인식하지 않는다)
WAGTAILADMIN_BASE_URL = 'http://localhost:8000'

ALLOWED_HOSTS = ['*']
