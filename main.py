"""Main application loop."""

import logging
import time

import config
from display.controller import DisplayController
from pages import aircraft


logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)


def main():
    display = DisplayController()

    logger.info("Display manager starting.")

    try:
        while True:
            try:
                logger.info("Rendering aircraft page...")
                image = aircraft.render()

                display.start()
                display.show(image)

            except Exception:
                logger.exception("Aircraft page update failed.")

            finally:
                try:
                    display.stop()
                except Exception:
                    logger.exception("Could not put display to sleep.")

            logger.info(
                "Next update in %d seconds.",
                config.DISPLAY_REFRESH_INTERVAL,
            )

            time.sleep(config.DISPLAY_REFRESH_INTERVAL)

    except KeyboardInterrupt:
        logger.info("Display manager stopped by user.")


if __name__ == "__main__":
    main()
