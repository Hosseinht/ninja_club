#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv  # noqa: F401


def main():
    """Run administrative tasks."""

    BASE_DIR = Path(__file__).resolve().parent  # noqa: N806
    DJANGO_ENV = os.getenv("DJANGO_ENV", "dev")  # noqa: N806

    env_file = BASE_DIR / ".envs" / f".env.{DJANGO_ENV}"
    if env_file.exists():
        load_dotenv(env_file)
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"config.settings.{DJANGO_ENV}")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
