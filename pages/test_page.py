"""Temporary test page for the carousel."""

from PIL import Image, ImageDraw, ImageFont


def render():
    image = Image.new("RGB", (800, 480), "white")
    draw = ImageDraw.Draw(image)

    font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        48,
    )

    draw.text((40, 190), "CAROUSEL TEST", fill="black", font=font)
    draw.text((40, 260), "Second page is working", fill="black")

    return image

