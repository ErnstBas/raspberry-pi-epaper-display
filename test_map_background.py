import logging
from PIL import Image

from display.controller import DisplayController

logging.basicConfig(level=logging.INFO)

display = DisplayController()

try:
    with Image.open("assets/pesaro_toner.png") as source:
        image = source.convert("RGB")

    display.start()
    display.show(image)

finally:
    display.stop()
