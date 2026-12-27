"""Tests for the page scheduler."""

from pages.scheduler import PageScheduler


pages = [
    {
        "name": "Aircraft",
        "display_duration": 2,
        "refresh_interval": 5,
    },
    {
        "name": "Weather",
        "display_duration": 3,
        "refresh_interval": 10,
    },
]

scheduler = PageScheduler(pages)

# First page
page = scheduler.next_page()
assert page["name"] == "Aircraft"
assert scheduler.should_refresh_data(page)

# Data should not need refreshing again immediately
assert not scheduler.should_refresh_data(page)

# Switch to the next page
import time
time.sleep(2.1)

assert scheduler.should_switch_page()

page = scheduler.next_page()
assert page["name"] == "Weather"

print("Scheduler tests passed.")