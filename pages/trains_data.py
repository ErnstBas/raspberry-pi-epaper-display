
import logging
from datetime import datetime

import requests

logger = logging.getLogger(__name__)

API_URL = (
    "https://www.viaggiatreno.it/infomobilita/"
    "resteasy/viaggiatreno/dettagliTratta/"
    "11/710/724/ES*,IC,EXP,EC,EN,REG/null"
)


def get_trains():
    """Retrieve trains currently reported on the line south of Pesaro."""

    try:
        response = requests.get(
            API_URL,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=20,
        )
        response.raise_for_status()

        directions = response.json()
        trains = []

        for direction in directions:
            direction_name = direction.get("tratta", "Unknown")

            for train in direction.get("treni", []):
                if not train.get("circolante", False):
                    continue

                last_seen = train.get("ultimoRilev")

                if last_seen:
                    last_seen = datetime.fromtimestamp(
                        last_seen / 1000
                    ).strftime("%H:%M")
                else:
                    last_seen = "--:--"

                trains.append({
                    "direction": direction_name,
                    "number": train.get("compNumeroTreno", "").strip(),
                    "origin": train.get("origine", ""),
                    "destination": train.get("destinazione", ""),
                    "departure": train.get("compOrarioPartenza", ""),
                    "arrival": train.get("compOrarioArrivo", ""),
                    "delay": train.get("ritardo"),
                    "last_seen": last_seen,
                    "category": train.get("categoria", ""),
                })

        logger.info("Retrieved %d passing trains", len(trains))
        return trains

    except (requests.RequestException, ValueError, TypeError) as error:
        logger.error("Could not retrieve passing trains: %s", error)
        return []
