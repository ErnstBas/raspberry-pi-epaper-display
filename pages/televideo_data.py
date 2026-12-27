
import logging
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime

import requests


logger = logging.getLogger(__name__)

RSS_URL = "https://www.rainews.it/rss/ultimora"


def get_news(limit=5):
    """Retrieve the latest RaiNews headlines."""

    try:
        response = requests.get(RSS_URL, timeout=15)
        response.raise_for_status()

        root = ET.fromstring(response.content)

        stories = []

        for item in root.findall(".//item")[:limit]:
            title = item.findtext("title", "").strip()
            description = item.findtext("description", "").strip()
            pub_date = item.findtext("pubDate", "").strip()

            try:
                published = parsedate_to_datetime(pub_date)
                published = published.astimezone()
                time_text = published.strftime("%H:%M")
            except (TypeError, ValueError):
                time_text = ""

            if title:
                stories.append({
                    "title": title,
                    "description": description,
                    "time": time_text,
                })

        logger.info("Retrieved %d Televideo stories", len(stories))
        return stories

    except (requests.RequestException, ET.ParseError) as error:
        logger.error("Could not retrieve Televideo news: %s", error)
        return []
