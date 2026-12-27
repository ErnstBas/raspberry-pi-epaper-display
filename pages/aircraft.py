"""Aircraft tracking page."""

import logging
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from pages.aircraft_data import (
    get_local_aircraft,
    get_flight_route,
    BBOX,
)


logger = logging.getLogger(__name__)

MAP_PATH = (
    Path(__file__).resolve().parent.parent
    / "assets"
    / "pesaro_toner.png"
)


def mercator_y(latitude):
    """Convert latitude to Web Mercator coordinates."""

    latitude = max(-85.0511, min(85.0511, latitude))
    lat_rad = math.radians(latitude)

    return math.log(
        math.tan(math.pi / 4 + lat_rad / 2)
    )


def map_coordinates(latitude, longitude, width, height):
    """Convert geographic coordinates to map pixel coordinates."""

    south, west, north, east = BBOX

    x_min = math.radians(west)
    x_max = math.radians(east)

    y_min = mercator_y(south)
    y_max = mercator_y(north)

    map_ratio = width / height
    bbox_ratio = (x_max - x_min) / (y_max - y_min)

    if bbox_ratio > map_ratio:
        required_y_span = (x_max - x_min) / map_ratio
        centre_y = (y_min + y_max) / 2
        y_min = centre_y - required_y_span / 2
        y_max = centre_y + required_y_span / 2
    else:
        required_x_span = (y_max - y_min) * map_ratio
        centre_x = (x_min + x_max) / 2
        x_min = centre_x - required_x_span / 2
        x_max = centre_x + required_x_span / 2

    x = math.radians(longitude)
    y = mercator_y(latitude)

    px = (x - x_min) / (x_max - x_min) * width
    py = (y_max - y) / (y_max - y_min) * height

    return int(px), int(py)


def draw_aircraft(image, x, y, heading):
    """Draw a small aircraft silhouette pointing in its direction."""

    size = 28

    symbol = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(symbol)

    plane = [
        (14, 1),
        (17, 10),
        (26, 17),
        (25, 20),
        (17, 18),
        (16, 25),
        (20, 27),
        (14, 26),
        (8, 27),
        (12, 25),
        (11, 18),
        (3, 20),
        (2, 17),
        (11, 10),
    ]

    draw.polygon(
        plane,
        fill="black",
        outline="white",
        width=1,
    )

    rotated = symbol.rotate(
        -heading,
        resample=Image.Resampling.BICUBIC,
    )

    image.alpha_composite(
        rotated,
        (x - size // 2, y - size // 2),
    )


def load_font():
    """Load a readable font, with a fallback."""

    try:
        return ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            12,
        )
    except OSError:
        return ImageFont.load_default()


def render():
    """Create and return the aircraft tracking page."""

    if not MAP_PATH.exists():
        raise FileNotFoundError(
            f"Map image not found: {MAP_PATH}"
        )

    with Image.open(MAP_PATH) as source:
        if source.size != (800, 480):
            raise ValueError(
                f"Expected an 800x480 map, received {source.size}."
            )

        image = source.convert("RGBA")

    aircraft = get_local_aircraft()

    logger.info(
        "Drawing %d aircraft on map.",
        len(aircraft),
    )

    draw = ImageDraw.Draw(image)
    font = load_font()

    for index, plane in enumerate(aircraft):

        lat = plane["lat"]
        lon = plane["lon"]

        heading = plane.get("track") or 0

        callsign = (plane.get("flight") or "Unknown").strip()
        aircraft_type = plane.get("t") or "Unknown"

        route = get_flight_route(callsign)

        if route:
            departure, arrival = route
            route_text = f"{departure} - {arrival}"
        else:
            route_text = "Route unknown"

        x, y = map_coordinates(
            lat,
            lon,
            image.width,
            image.height,
        )

        draw_aircraft(image, x, y, heading)

        label_y = y + 18 if index % 2 == 0 else y - 34

        draw.text(
            (x + 15, label_y),
            f"{callsign}  {aircraft_type}",
            font=font,
            fill="black",
            stroke_width=2,
            stroke_fill="white",
        )

        draw.text(
            (x + 15, label_y + 14),
            route_text,
            font=font,
            fill="black",
            stroke_width=2,
            stroke_fill="white",
        )

        logger.info(
            "%s: %s, %s",
            callsign,
            route_text,
            (lat, lon),
        )

    return image.convert("RGB")
