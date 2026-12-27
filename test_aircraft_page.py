import logging

from display.controller import DisplayController
from pages import aircraft


logging.basicConfig(level=logging.INFO)

display = DisplayController()

try:
    image = aircraft.render()

    display.start()
    display.show(image)

finally:
    display.stop()
