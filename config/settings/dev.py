from os import getenv, path  # noqa: F401

from .base import *  # noqa: F403

SECRET_KEY = getenv("SECRET_KEY")

DEBUG = True

ALLOWED_HOSTS = [
    "localhost",
    "127.0.0.1",
    "0.0.0.0",
]

INSTALLED_APPS += [  # noqa: F405
    "debug_toolbar",
]
MIDDLEWARE += [  # noqa: F405
    "debug_toolbar.middleware.DebugToolbarMiddleware",  # Development-specific middleware
]
INTERNAL_IPS = [
    "127.0.0.1",
]

DEBUG_TOOLBAR_CONFIG = {
    # display django debug toolbar in docker
    "SHOW_TOOLBAR_CALLBACK": lambda request: True
}

# CORS_ALLOWED_ORIGINS = [
#     "http://localhost:8000",
# ]
# CORS_ALLOW_CREDENTIALS = True
