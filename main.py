"""Main application loop."""

import logging
import time

import config
from display.controller import DisplayController
from pages.registry import PAGES
from pages.scheduler import PageScheduler


logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)


def main():
    display = DisplayController()
    scheduler = PageScheduler(PAGES)

    current_page = None
    page_images = {}
    page_changed = False

    logger.info("Display manager starting.")

    try:
        while True:
            try:
                if scheduler.should_switch_page():
                    current_page = scheduler.next_page()
                    page_changed = True

                page_name = current_page["name"]

                if (
                    scheduler.should_refresh_data(current_page)
                    or page_name not in page_images
                ):
                    logger.info("Rendering page: %s", page_name)
                    page_images[page_name] = current_page["module"].render()
                    page_changed = True

                if page_changed:
                    display.start()
                    display.show(page_images[page_name])
                    display.stop()
                    page_changed = False

                time.sleep(1)

            except Exception:
                logger.exception("Page update failed.")

                try:
                    display.stop()
                except Exception:
                    logger.exception("Could not put display to sleep.")

                time.sleep(5)

    except KeyboardInterrupt:
        logger.info("Display manager stopped by user.")

    finally:
        try:
            display.stop()
        except Exception:
            logger.exception("Could not put display to sleep.")


if __name__ == "__main__":
    main()
