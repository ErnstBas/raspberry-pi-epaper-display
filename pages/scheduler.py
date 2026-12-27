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
        """Select the next page in the registry."""
        self.current_index = (self.current_index + 1) % len(self.pages)

        page = self.pages[self.current_index]
        self.page_started_at = time.monotonic()

        logger.info("Selected page: %s", page["name"])

        return page

    def should_switch_page(self):
        """Check whether the current page's display duration has elapsed."""
        if self.current_index < 0:
            return True

        page = self.pages[self.current_index]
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

