"""Page rotation scheduler."""

import logging
import time

logger = logging.getLogger(__name__)


class PageScheduler:
    def __init__(self, pages):
        if not pages:
            raise ValueError("At least one page must be registered.")

        self.pages = pages
        self.current_index = -1
        self.page_started_at = 0
        self.last_refresh = {}

    def next_page(self):
        """Select the next available page in the registry."""
        for _ in range(len(self.pages)):
            self.current_index = (
                self.current_index + 1
            ) % len(self.pages)

            page = self.pages[self.current_index]
            is_available = page.get("is_available", lambda: True)

            if is_available():
                self.page_started_at = time.monotonic()
                logger.info("Selected page: %s", page["name"])
                return page

            logger.debug("Skipping unavailable page: %s", page["name"])

        raise RuntimeError("No pages are currently available.")

    def should_switch_page(self):
        """Check whether the current page should be replaced."""
        if self.current_index < 0:
            return True

        page = self.pages[self.current_index]

        # Immediately leave a page that is no longer available.
        is_available = page.get("is_available", lambda: True)

        if not is_available():
            logger.info("Current page is no longer available: %s", page["name"])
            return True

        elapsed = time.monotonic() - self.page_started_at

        return elapsed >= page["display_duration"]

    def should_refresh_data(self, page):
        """Check whether a page's data should be refreshed."""
        now = time.monotonic()
        last = self.last_refresh.get(page["name"], 0)

        if now - last >= page["refresh_interval"]:
            self.last_refresh[page["name"]] = now
            return True

        return False

