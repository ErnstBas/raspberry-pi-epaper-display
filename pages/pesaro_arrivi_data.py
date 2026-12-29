
"""Retrieve train arrivals at Pesaro station."""

import logging
from datetime import datetime
from urllib.parse import quote

import requests

logger = logging.getLogger(__name__)

STATION = "S07104"

BASE_URL = (
    "https://www.viaggiatreno.it/infomobilita/"
    "resteasy/viaggiatreno/arrivi"
)


def get_remarks(train):
    """Return a short Italian description of the train status."""

    if train.get("nonPartito", False):
        return "Non partito"

    status = train.get("compRitardo") or []
    status_text = str(status[0]).lower() if status else ""

    if "cancell" in status_text or "soppress" in status_text:
        return "Cancellato"

    delay = train.get("ritardo")

    if delay is None:
        return "—"

    if delay > 0:
        return f"+{delay} min"

    if delay < 0:
        return f"Anticipo {abs(delay)} min"

    return "Regolare"


def get_trains():
    """Retrieve scheduled arrivals at Pesaro station."""

    orario = datetime.now().astimezone().strftime(
        "%a %b %d %Y %H:%M:%S GMT%z"
    )

    url = f"{BASE_URL}/{STATION}/{quote(orario, safe='')}"

    try:
        response = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=20,
        )
        response.raise_for_status()

        arrivals = response.json()

        if not isinstance(arrivals, list):
            logger.error("Unexpected arrivals response format")
            return []

        trains = []

        for train in arrivals:
            number = str(
                train.get("compNumeroTreno")
                or train.get("numeroTreno")
                or ""
            ).strip()

            platform = (
                train.get("binarioEffettivoArrivoDescrizione")
                or train.get("binarioProgrammatoArrivoDescrizione")
                or "—"
            )

            trains.append({
                "number": number,
                "origin": train.get("origine") or "",
                "destination": "PESARO",
                "arrival": train.get("compOrarioArrivo") or "",
                "delay": train.get("ritardo"),
                "platform": platform,
                "circulating": train.get("circolante", False),
                "remarks": get_remarks(train),
            })

        logger.info("Retrieved %d station arrivals", len(trains))
        return trains

    except (requests.RequestException, ValueError, TypeError) as error:
        logger.error("Could not retrieve train arrivals: %s", error)
        return []
