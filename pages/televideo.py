
import logging
from PIL import Image, ImageDraw, ImageFont

from pages.televideo_data import get_news


logger = logging.getLogger(__name__)

WIDTH = 800
HEIGHT = 480

FONT_DIR = "/usr/share/fonts/truetype/quicksand"

BACKGROUND = (255, 255, 255)
RED = (180, 180, 180)
YELLOW = (0, 0, 0)
WHITE = (0, 0, 0)
GREY = (90, 90, 90)


def load_font(size, bold=False):
    """Load a Quicksand font."""
    filename = "Quicksand-Bold.ttf" if bold else "Quicksand-Regular.ttf"
    return ImageFont.truetype(f"{FONT_DIR}/{filename}", size)


def wrap_text(draw, text, font, max_width):
    """Wrap text to fit the available width."""
    words = text.split()
    lines = []
    current = ""

    for word in words:
        test = f"{current} {word}".strip()

        if draw.textbbox((0, 0), test, font=font)[2] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines


def render():
    """Render the Rai Televideo news page."""

    image = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(image)

    stories = get_news(limit=5)

    # Header
    draw.rectangle((0, 0, WIDTH, 66), fill=RED)

    draw.text(
        (25, 12),
        "RAI TELETEXT",
        font=load_font(30, bold=True),
        fill=WHITE,
    )

    draw.text(
        (WIDTH - 155, 18),
        "101",
        font=load_font(27, bold=True),
        fill=YELLOW,
    )

    # Section title
    draw.text(
        (25, 78),
        "ULTIMA ORA",
        font=load_font(25, bold=True),
        fill=YELLOW,
    )

    draw.text(
        (WIDTH - 145, 84),
        "NEWS",
        font=load_font(17, bold=True),
        fill=GREY,
    )

    draw.line((25, 116, WIDTH - 25, 116), fill=GREY, width=1)

    # News stories
    if not stories:
        draw.text(
            (25, 160),
            "Notizie momentaneamente non disponibili.",
            font=load_font(22),
            fill=WHITE,
        )
    else:
        y = 128

        for index, story in enumerate(stories):
            title_font = load_font(20, bold=True)
            description_font = load_font(15)

            # Publication time
            time = story["time"]
            draw.text(
                (WIDTH - 85, y),
                time,
                font=load_font(17, bold=True),
                fill=YELLOW,
            )

            # Headline
            title_lines = wrap_text(
                draw,
                story["title"],
                title_font,
                WIDTH - 135,
            )

            for line in title_lines[:2]:
                draw.text((25, y), line, font=title_font, fill=WHITE)
                y += 24

            # Summary
            description_lines = wrap_text(
                draw,
                story["description"],
                description_font,
                WIDTH - 55,
            )

            for line in description_lines[:2]:
                draw.text(
                    (25, y),
                    line,
                    font=description_font,
                    fill=GREY,
                )
                y += 19

            y += 9

            if index < len(stories) - 1:
                draw.line(
                    (25, y, WIDTH - 25, y),
                    fill=(55, 70, 100),
                    width=1,
                )
                y += 9

    # Footer
    draw.rectangle((0, 449, WIDTH, HEIGHT), fill=RED)

    draw.text(
        (25, 456),
        "RAI TELETEXT  |  PAGINA 101",
        font=load_font(15, bold=True),
        fill=WHITE,
    )

    draw.text(
        (WIDTH - 180, 456),
        "ULTIMA ORA",
        font=load_font(15, bold=True),
        fill=YELLOW,
    )

    logger.info("Televideo page rendered successfully.")

    return image
