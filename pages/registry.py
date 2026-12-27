"""Registry of pages available to the display manager."""

from pages import aircraft


PAGES = [
    {
        "name": "Aircraft",
        "module": aircraft,
        "display_duration": 60,
        "refresh_interval": 60,
    },
]
