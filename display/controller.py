
"""Central controller for the Waveshare 7.5-inch V2 display."""

import logging

from display.drivers import epd7in5_V2
from PIL import Image

logger = logging.getLogger(__name__)


class DisplayController:

    def __init__(self):
        self.epd = epd7in5_V2.EPD()
        self.initialised = False

    def start(self):
        """Initialise the physical display."""
        if self.initialised:
            return

        logger.info("Initialising e-paper display...")

        result = self.epd.init()

        if result != 0:
            raise RuntimeError(
                f"Display initialisation failed: {result}"
            )

        self.initialised = True
        logger.info("Display initialised.")

    def show(self, image):
        """Display a Pillow image."""
        if not self.initialised:
            raise RuntimeError("Display has not been initialised.")

        if not isinstance(image, Image.Image):
            raise TypeError("Expected a Pillow Image object.")

        if image.size != (800, 480):
            raise ValueError(
                f"Expected an 800x480 image, received {image.size}."
            )

        logger.info("Updating e-paper display...")

        buffer = self.epd.getbuffer(image)
        self.epd.display(buffer)

        logger.info("Display update completed.")

    def stop(self):
        """Put the display to sleep and release hardware resources."""
        if not self.initialised:
            return

        logger.info("Putting display to sleep...")

        try:
            self.epd.sleep()
        finally:
            self.initialised = False

        logger.info("Display stopped.")
