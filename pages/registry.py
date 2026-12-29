
from pages import aircraft
from pages import weather
from pages import televideo
from pages import nos_teletekst
from pages import pesaro_arrivi
from pages import now_playing

PAGES = [
    {
        "name": "Aircraft",
        "module": aircraft,
        "display_duration": 60,
        "refresh_interval": 60,
    },
    {
        "name": "Weather",
        "module": weather,
        "display_duration": 60,
        "refresh_interval": 900,
    },
    {
        "name": "Televideo",
        "module": televideo,
        "display_duration": 60,
        "refresh_interval": 300,
    },
    {
        "name": "NOS Teletekst",
        "module": nos_teletekst,
        "display_duration": 60,
        "refresh_interval": 300,
    },
    {
        "name": "Pesaro Arrivals",
        "module": pesaro_arrivi,
        "display_duration": 60,
        "refresh_interval": 60,
    },
    {
        "name": "Now Playing",
        "module": now_playing,
        "display_duration": 60,
        "refresh_interval": 5,
        "is_available": lambda: (
            now_playing.get_now_playing() is not None
        ),
    },
]
