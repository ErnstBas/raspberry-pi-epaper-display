
import logging
import re
from html import unescape

import requests


logger = logging.getLogger(__name__)

API_URL = "https://teletekst-data.nos.nl/json/101"


def get_news(limit=5):
    """Retrieve the latest headlines from NOS Teletekst page 101."""

    try:
        response = requests.get(API_URL, timeout=15)
        response.raise_for_status()

        page = response.json()
        content = page.get("content", "")

        pattern = (
            r'<span class="cyan[^"]*">\s*(.*?)</span>'
            r'<span class="yellow[^"]*">\s*'
            r'<a[^>]*href="#(\d+)"'
        )

        matches = re.findall(pattern, content)

        stories = []

        for headline, page_number in matches[:limit]:
            stories.append({
                "title": unescape(headline).strip(),
                "page": page_number,
            })

        logger.info("Retrieved %d NOS Teletekst headlines", len(stories))
        return stories

    except (requests.RequestException, ValueError) as error:
        logger.error("Could not retrieve NOS Teletekst: %s", error)
        return []
