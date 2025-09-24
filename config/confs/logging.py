# logging.py
import os

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "rich": {
            "()": "logging.Formatter",
            "format": "%(name)s.%(funcName)s:%(lineno)d - %(message)s",
            "datefmt": "[%X]",
        },
        "rich_detailed": {
            "()": "logging.Formatter",
            "format": "[%(levelname)s] %(name)s.%(funcName)s:%(lineno)d - %(message)s",
            "datefmt": "[%X]",
        },
    },
    "handlers": {
        "rich_console": {
            "()": "rich.logging.RichHandler",
            "level": "DEBUG",
            "formatter": "rich",
            "rich_tracebacks": True,
            "tracebacks_suppress": ["django", "ninja", "social_core", "social_django"],
            "show_time": True,
            "show_level": True,
            "show_path": True,
            "markup": True,
        },
    },
    "root": {
        "handlers": ["rich_console"],
        "level": "INFO",
    },
    "loggers": {
        "django": {
            "handlers": ["rich_console"],
            "level": "INFO",
            "propagate": False,
        },
        "apps.users": {
            "handlers": ["rich_console"],
            "level": "DEBUG" if os.getenv("DJANGO_DEBUG") == "True" else "INFO",
            "propagate": False,
        },
        "social_core": {
            "handlers": ["rich_console"],
            "level": "INFO",
            "propagate": False,
        },
        "social_django": {
            "handlers": ["rich_console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}
