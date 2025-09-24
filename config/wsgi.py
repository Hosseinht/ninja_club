"""
WSGI config for config project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os
from pathlib import Path

from django.core.wsgi import get_wsgi_application
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve(strict=True).parent.parent.parent

DJANGO_ENV = os.getenv("DJANGO_ENV", "dev")
env_file = BASE_DIR / ".envs" / f".env.{DJANGO_ENV}"
if env_file.exists():
    load_dotenv(env_file)

# Set the Django settings module
os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"config.settings.{DJANGO_ENV}")

application = get_wsgi_application()
