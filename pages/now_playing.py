"""Now Playing page."""

import logging
from PIL import Image, ImageDraw, ImageFont

from pages.now_playing_data import get_now_playing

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


def wrap_text(draw, text, font, max_width):
    """Wrap text to fit within the available width."""
    words = text.split()
    lines = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()

        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines


def render():
    image = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(image)

    title_font = load_font(25, True)
    heading_font = load_font(18, True)
    artist_font = load_font(29, True)
    track_font = load_font(24)
    detail_font = load_font(18)
    small_font = load_font(14)

    music = get_now_playing()

    if not music:
        return image

    source = music.get("source", "Music")
    title = music.get("title", "")
    artist = music.get("artist", "")
    album = music.get("album", "")
    station = music.get("station", "")
    composer = music.get("composer", "")
    show = music.get("show", "")

    # Header
    draw.rectangle((0, 0, WIDTH, 48), fill=GREY)
    draw.text((20, 9), "NOW PLAYING", font=title_font, fill=BLACK)
    draw.text((650, 14), source.upper(), font=small_font, fill=BLACK)

    y = 85

    if station:
        draw.text((25, y), station, font=heading_font, fill=BLACK)
        y += 48

    if artist:
        artist_lines = artist.splitlines()
        max_artists = 3

        if len(artist_lines) > max_artists:
            artist_lines = artist_lines[:max_artists]
            artist_lines[-1] += " ..."

        for line in artist_lines:
            draw.text((25, y), line, font=artist_font, fill=BLACK)
            y += 35

        y += 10

    if title:
        lines = wrap_text(draw, title, track_font, 740)
        for line in lines[:4]:
            draw.text((25, y), line, font=track_font, fill=BLACK)
            y += 36

    if album:
        y += 15
        draw.text((25, y), f"Album: {album}", font=detail_font, fill=BLACK)
        y += 32

    if composer:
        draw.text((25, y), f"Composer: {composer}", font=detail_font, fill=BLACK)
        y += 32

    if show:
        draw.text((25, y), f"Programme: {show}", font=detail_font, fill=BLACK)

    # Footer
    draw.rectangle((0, 445, WIDTH, HEIGHT), fill=GREY)
    draw.text(
        (20, 453),
        "Currently playing on the Raspberry Pi",
        font=small_font,
        fill=BLACK,
    )

    return image

