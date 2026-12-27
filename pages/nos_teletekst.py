
import logging
from PIL import Image, ImageDraw, ImageFont

from pages.nos_teletekst_data import get_news


logger = logging.getLogger(__name__)

WIDTH = 800
HEIGHT = 480

FONT_DIR = "/usr/share/fonts/truetype/quicksand"

BACKGROUND = (255, 255, 255)
GREY_BAR = (180, 180, 180)
BLACK = (0, 0, 0)
DARK_GREY = (90, 90, 90)
LIGHT_GREY = (215, 215, 215)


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
    """Render the NOS Teletekst news page."""

    image = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(image)

    stories = get_news(limit=5)

    # Header
    draw.rectangle((0, 0, WIDTH, 66), fill=GREY_BAR)

    draw.text(
        (25, 12),
        "NOS TELETEKST",
        font=load_font(30, bold=True),
        fill=BLACK,
    )

    draw.text(
        (WIDTH - 155, 18),
        "101",
        font=load_font(27, bold=True),
        fill=BLACK,
    )

    # Section title
    draw.text(
        (25, 78),
        "NIEUWS",
        font=load_font(25, bold=True),
        fill=BLACK,
    )

    draw.text(
        (WIDTH - 145, 84),
        "NEDERLAND",
        font=load_font(17, bold=True),
        fill=DARK_GREY,
    )

    draw.line((25, 116, WIDTH - 25, 116), fill=LIGHT_GREY, width=1)

    # News stories
    if not stories:
        draw.text(
            (25, 160),
            "Nieuws momenteel niet beschikbaar.",
            font=load_font(22),
            fill=BLACK,
        )
    else:
        y = 132

        for index, story in enumerate(stories):
            title_font = load_font(20, bold=True)

            # Teletekst page number
            draw.text(
                (WIDTH - 75, y),
                story["page"],
                font=load_font(17, bold=True),
                fill=DARK_GREY,
            )

            # Headline
            title_lines = wrap_text(
                draw,
                story["title"],
                title_font,
                WIDTH - 120,
            )

            for line in title_lines[:2]:
                draw.text((25, y), line, font=title_font, fill=BLACK)
                y += 24

            y += 15

            if index < len(stories) - 1:
                draw.line(
                    (25, y, WIDTH - 25, y),
                    fill=LIGHT_GREY,
                    width=1,
                )
                y += 12

    # Footer
    draw.rectangle((0, 449, WIDTH, HEIGHT), fill=GREY_BAR)

    draw.text(
        (25, 456),
        "NOS TELETEKST  |  PAGINA 101",
        font=load_font(15, bold=True),
        fill=BLACK,
    )

    draw.text(
        (WIDTH - 180, 456),
        "NIEUWS",
        font=load_font(15, bold=True),
        fill=BLACK,
    )

    logger.info("NOS Teletekst page rendered successfully.")

    return image
