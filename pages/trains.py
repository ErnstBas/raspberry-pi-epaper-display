
import logging
from PIL import Image, ImageDraw, ImageFont

from pages.trains_data import get_trains

logger = logging.getLogger(__name__)

WIDTH = 800
HEIGHT = 480

BACKGROUND = (255, 255, 255)
GREY = (180, 180, 180)
BLACK = (0, 0, 0)
DARK_GREY = (90, 90, 90)

FONT_DIR = "/usr/share/fonts/truetype/quicksand"


def load_font(size, bold=False):
    name = "Quicksand-Bold.ttf" if bold else "Quicksand-Regular.ttf"
    return ImageFont.truetype(f"{FONT_DIR}/{name}", size)


def render():
    image = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(image)

    title_font = load_font(25, True)
    heading_font = load_font(19, True)
    train_font = load_font(25, True)
    text_font = load_font(15)
    small_font = load_font(13)

    # Header
    draw.rectangle((0, 0, WIDTH, 48), fill=GREY)
    draw.text((20, 9), "PASSING TRAINS", font=title_font, fill=BLACK)
    draw.text((620, 14), "PESARO SOUTH", font=small_font, fill=BLACK)

    trains = get_trains()

    # Two directional columns
    columns = [
        {
            "name": "TOWARDS ANCONA",
            "direction": "Pesaro - Falconara",
            "x": 20,
        },
        {
            "name": "TOWARDS PESARO",
            "direction": "Falconara - Pesaro",
            "x": 410,
        },
    ]

    column_width = 370

    for column in columns:
        x = column["x"]

        draw.rectangle(
            (x, 65, x + column_width, 100),
            fill=GREY,
        )
        draw.text(
            (x + 12, 72),
            column["name"],
            font=heading_font,
            fill=BLACK,
        )

        direction_trains = [
            train for train in trains
            if train["direction"] == column["direction"]
        ]

        if not direction_trains:
            draw.text(
                (x + 12, 125),
                "No trains currently reported",
                font=text_font,
                fill=DARK_GREY,
            )
            continue

        y = 112

        for train in direction_trains[:5]:
            draw.text(
                (x + 12, y),
                train["number"] or "Unknown train",
                font=train_font,
                fill=BLACK,
            )

            delay = train["delay"]
            if delay is None:
                delay_text = "Delay unknown"
            elif delay > 0:
                delay_text = f"+{delay} min"
            elif delay < 0:
                delay_text = f"{delay} min"
            else:
                delay_text = "On time"

            draw.text(
                (x + 220, y + 7),
                delay_text,
                font=text_font,
                fill=BLACK,
            )

            y += 34

            route = (
                f'{train["origin"]} -> {train["destination"]}'
            )
            draw.text(
                (x + 12, y),
                route[:42],
                font=text_font,
                fill=DARK_GREY,
            )

            draw.text(
                (x + 12, y + 21),
                f'Last detected: {train["last_seen"]}',
                font=small_font,
                fill=DARK_GREY,
            )

            y += 55

            draw.line(
                (x + 10, y, x + column_width - 10, y),
                fill=GREY,
                width=1,
            )
            y += 10

    # Footer
    draw.rectangle((0, 445, WIDTH, HEIGHT), fill=GREY)
    draw.text(
        (20, 453),
        "ViaggiaTreno | Passenger services reported on the southern line",
        font=small_font,
        fill=BLACK,
    )

    return image
