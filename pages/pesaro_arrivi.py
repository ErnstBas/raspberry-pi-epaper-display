
"""Render upcoming train arrivals at Pesaro station."""

import logging
from datetime import datetime

from PIL import Image, ImageDraw, ImageFont

from pages.pesaro_arrivi_data import get_trains

logger = logging.getLogger(__name__)

WIDTH = 800
HEIGHT = 480

BACKGROUND = (255, 255, 255)
GREY = (180, 180, 180)
BLACK = (0, 0, 0)

FONT_DIR = "/usr/share/fonts/truetype/quicksand"


def load_font(size, bold=False):
    name = "Quicksand-Bold.ttf" if bold else "Quicksand-Regular.ttf"
    return ImageFont.truetype(f"{FONT_DIR}/{name}", size)


def get_upcoming_trains(trains):
    """Return upcoming arrivals ordered by scheduled arrival time."""

    now = datetime.now().astimezone()
    current_minutes = now.hour * 60 + now.minute

    upcoming = []

    for train in trains:
        try:
            hour, minute = map(int, train["arrival"].split(":"))
            arrival_minutes = hour * 60 + minute

            difference = arrival_minutes - current_minutes

            # Handle arrivals shortly after midnight.
            if difference < -720:
                difference += 1440

            if difference < 0:
                continue

            upcoming.append((difference, train))

        except (ValueError, KeyError, AttributeError):
            logger.warning("Skipping train with invalid arrival time")

    upcoming.sort(key=lambda item: item[0])

    return [train for _, train in upcoming]


def render():
    image = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(image)

    title_font = load_font(26, True)
    heading_font = load_font(15, True)
    time_font = load_font(30, True)
    number_font = load_font(21, True)
    origin_font = load_font(23, True)
    detail_font = load_font(17)
    small_font = load_font(13)

    # Header
    draw.rectangle((0, 0, WIDTH, 52), fill=GREY)

    draw.text(
        (20, 10),
        "PESARO - ARRIVI",
        font=title_font,
        fill=BLACK,
    )

    draw.text(
        (615, 17),
        "PROSSIMI TRENI",
        font=small_font,
        fill=BLACK,
    )

    # Retrieve and sort arrivals
    trains = get_upcoming_trains(get_trains())
    visible_trains = trains[:4]

    # Column headings
    draw.text((20, 65), "ORA", font=heading_font, fill=BLACK)
    draw.text((130, 65), "TRENO", font=heading_font, fill=BLACK)
    draw.text((310, 65), "PROVENIENZA", font=heading_font, fill=BLACK)
    draw.text((590, 65), "BINARIO", font=heading_font, fill=BLACK)
    draw.text((680, 65), "RITARDO", font=heading_font, fill=BLACK)

    # Arrival rows
    row_top = 92
    row_height = 85

    if not visible_trains:
        draw.text(
            (25, 190),
            "Nessun treno in arrivo",
            font=origin_font,
            fill=BLACK,
        )

    for index, train in enumerate(visible_trains):
        y = row_top + index * row_height

        # Arrival time
        draw.text(
            (20, y + 15),
            train["arrival"],
            font=time_font,
            fill=BLACK,
        )

        # Train number
        draw.text(
            (130, y + 22),
            train["number"],
            font=number_font,
            fill=BLACK,
        )

        # Origin
        origin_bbox = draw.textbbox((0, 0), train["origin"], font=origin_font)
        origin_height = origin_bbox[3] - origin_bbox[1]

        draw.text(
            (310, y + (55 - origin_height) // 2),
            train["origin"],
            font=origin_font,
            fill=BLACK,
        )

        # Platform number
        draw.text(
            (590, y + 22),
            train["platform"],
            font=number_font,
            fill=BLACK,
        )

        # Delay or status
        draw.text(
            (680, y + 25),
            train["remarks"],
            font=detail_font,
            fill=BLACK,
        )

        # Row separator
        if index < len(visible_trains) - 1:
            draw.line(
                (20, y + row_height - 2, 780, y + row_height - 2),
                fill=GREY,
                width=1,
            )

    # Footer
    draw.rectangle((0, 445, WIDTH, HEIGHT), fill=GREY)

    update_time = datetime.now().astimezone().strftime("%H:%M")

    draw.text(
        (20, 453),
        f"Aggiornamento: {update_time}",
        font=small_font,
        fill=BLACK,
    )

    draw.text(
        (610, 453),
        f"Treni in arrivo: {len(trains)}",
        font=small_font,
        fill=BLACK,
    )

    return image
