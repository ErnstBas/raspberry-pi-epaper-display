
"""Weather forecast page."""

import logging
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from pages.weather_data import get_weather


logger = logging.getLogger(__name__)

WIDTH = 800
HEIGHT = 480

FONT_DIR = Path("/usr/share/fonts/truetype/quicksand")
ICON_DIR = Path("/usr/share/icons/Adwaita/96x96/status")


WEATHER_ICONS = {
    0: "weather-clear",
    1: "weather-few-clouds",
    2: "weather-few-clouds",
    3: "weather-overcast",
    45: "weather-fog",
    48: "weather-fog",
    51: "weather-showers-scattered",
    53: "weather-showers-scattered",
    55: "weather-showers",
    61: "weather-showers-scattered",
    63: "weather-showers",
    65: "weather-showers",
    71: "weather-snow",
    73: "weather-snow",
    75: "weather-snow",
    80: "weather-showers-scattered",
    81: "weather-showers",
    82: "weather-showers",
    95: "weather-storm",
    96: "weather-storm",
    99: "weather-storm",
}

def compass_direction(degrees):
    """Convert wind direction in degrees to a compass direction."""
    directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    index = round(degrees / 45) % 8
    return directions[index]

def load_font(size, bold=False):
    """Load Quicksand, with a default font fallback."""

    filename = "Quicksand-Bold.ttf" if bold else "Quicksand-Regular.ttf"
    path = FONT_DIR / filename

    try:
        return ImageFont.truetype(str(path), size)
    except OSError:
        return ImageFont.load_default()


def draw_weather_icon(image, centre, code, size=64):
    """Load and draw an Adwaita weather icon."""

    icon_name = WEATHER_ICONS.get(code, "weather-overcast")
    path = ICON_DIR / f"{icon_name}-symbolic.symbolic.png"

    try:
        with Image.open(path) as source:
            icon = source.convert("RGBA")

        icon = icon.resize(
            (size, size),
            Image.Resampling.LANCZOS,
        )

        x, y = centre
        position = (int(x - size / 2), int(y - size / 2))

        image.paste(icon, position, icon)

    except OSError:
        logger.exception("Could not load weather icon: %s", path)


def format_day(date_string):
    """Convert an ISO date into a short weekday name."""

    date = datetime.strptime(date_string, "%Y-%m-%d")
    return date.strftime("%a").upper()


def render():
    """Create and return the weather page."""

    weather = get_weather()

    image = Image.new("RGB", (WIDTH, HEIGHT), "white")
    draw = ImageDraw.Draw(image)

    # Fonts
    font_small = load_font(17)
    font_medium = load_font(22)
    font_large = load_font(88, bold=True)
    font_heading = load_font(28, bold=True)
    font_forecast = load_font(18, bold=True)

    # Header
    now = datetime.fromisoformat(weather["time"])

    draw.text(
        (35, 22),
        "PESARO",
        font=font_heading,
        fill="black",
    )

    draw.text(
        (35, 57),
        now.strftime("%A, %d %B %Y"),
        font=font_small,
        fill="black",
    )

    draw.text(
        (765, 30),
        now.strftime("%H:%M"),
        font=font_heading,
        fill="black",
        anchor="ra",
    )

    draw.line((35, 95, 765, 95), fill="black", width=2)

    # Current conditions: left section
    draw_weather_icon(
        image,
        (125, 190),
        weather["weather_code"],
        size=105,
    )

    draw.text(
        (220, 115),
        f'{weather["temperature"]:.1f}°',
        font=font_large,
        fill="black",
    )

    draw.text(
        (225, 215),
        weather["description"],
        font=font_medium,
        fill="black",
    )

    draw.text(
        (225, 247),
        f'Feels like {weather["feels_like"]:.1f}°',
        font=font_small,
        fill="black",
    )

    # Vertical divider
    draw.line((465, 120, 465, 285), fill="black", width=1)

    # Current conditions: right section
    details = [
        ("HUMIDITY", f'{weather["humidity"]}%'),
        (
            "WIND",
            f'{weather["wind_speed"]:.1f} km/h '
            f'{compass_direction(weather["wind_direction"])}',
        ),
        ("PRECIPITATION", f'{weather["precipitation"]:.1f} mm'),
    ]

    for index, (label, value) in enumerate(details):
        y = 125 + index * 55

        draw.text(
            (495, y),
            label,
            font=font_small,
            fill="black",
        )

        draw.text(
            (755, y - 2),
            value,
            font=font_medium,
            fill="black",
            anchor="ra",
        )

    # Forecast section
    draw.line((35, 310, 765, 310), fill="black", width=2)

    draw.text(
        (35, 325),
        "FIVE-DAY FORECAST",
        font=font_small,
        fill="black",
    )

    column_width = 146

    for index, day in enumerate(weather["forecast"]):
        x = 35 + index * column_width

        if index > 0:
            draw.line(
                (x - 10, 360, x - 10, 460),
                fill="black",
                width=1,
            )

        draw.text(
            (x + 55, 360),
            format_day(day["date"]),
            font=font_forecast,
            fill="black",
            anchor="mt",
        )

        draw_weather_icon(
            image,
            (x + 55, 405),
            day["code"],
            size=42,
        )

        draw.text(
            (x + 55, 446),
            f'{day["maximum"]:.0f}° / {day["minimum"]:.0f}°',
            font=font_small,
            fill="black",
            anchor="mt",
        )

    logger.info("Weather page rendered successfully.")

    return image
