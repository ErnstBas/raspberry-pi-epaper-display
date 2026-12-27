"""Check whether an aircraft is inside the aircraft filtering area."""

import logging
from urllib.parse import quote

import requests


logger = logging.getLogger(__name__)

# Pesaro search centre
LAT = 43.91
LON = 12.91
RADIUS_NM = 100

# Approximate map extent, using a 512-pixel world scale
# Centre: 43.91, 12.91; zoom: 8
BBOX = (43.43321, 11.81137, 44.38300, 14.00863)

# Aircraft filtering area
# Only display aircraft within the visible map area
AIRCRAFT_BBOX = BBOX


AIRCRAFT_URL = (
    f"https://api.adsb.lol/v2/point/"
    f"{LAT}/{LON}/{RADIUS_NM}"
)

ROUTE_URL = "https://api.adsbdb.com/v0/callsign/"

# Cache successful route lookups during the application session
ROUTE_CACHE = {}

def get_aircraft():
    """Retrieve aircraft from ADSB.lol."""

    headers = {
        "Accept": "application/json",
    }

    response = requests.get(
        AIRCRAFT_URL,
        headers=headers,
        timeout=20,
    )

    response.raise_for_status()

    return response.json().get("ac", [])


def inside_bbox(aircraft):
    """Check whether an aircraft is inside our map boundaries."""

    south, west, north, east = AIRCRAFT_BBOX

    lat = aircraft.get("lat")
    lon = aircraft.get("lon")

    if lat is None or lon is None:
        return False

    return (
        south <= lat <= north
        and west <= lon <= east
    )


def get_local_aircraft():
    """Retrieve aircraft and keep only those inside our map."""

    aircraft = get_aircraft()

    local_aircraft = [
        plane for plane in aircraft
        if inside_bbox(plane)
    ]

    logger.info(
        "Aircraft returned: %d; inside map boundaries: %d",
        len(aircraft),
        len(local_aircraft),
    )

    return local_aircraft


def get_flight_route(callsign):
    """Look up departure and arrival airports for a callsign."""

    if not callsign or callsign == "Unknown":
        return None

    # Return cached route if available
    if callsign in ROUTE_CACHE:
        logger.debug("Using cached route for %s", callsign)
        return ROUTE_CACHE[callsign]

    url = ROUTE_URL + quote(callsign, safe="")

    try:
        response = requests.get(url, timeout=8)

        if response.status_code != 200:
            return None

        data = response.json()

        route = (
            data.get("response", {})
                .get("flightroute")
        )

        if not route:
            return None

        origin = route.get("origin") or {}
        destination = route.get("destination") or {}

        departure = (
            origin.get("iata_code")
            or origin.get("icao_code")
            or "???"
        )

        arrival = (
            destination.get("iata_code")
            or destination.get("icao_code")
            or "???"
        )

        result = (departure, arrival)

        # Store successful result
        ROUTE_CACHE[callsign] = result

        logger.info(
            "Cached route for %s: %s - %s",
            callsign,
            departure,
            arrival,
        )

        return result

    except requests.RequestException as error:
        logger.warning(
            "Route lookup failed for %s: %s",
            callsign,
            error,
        )
        return None

    except (ValueError, AttributeError):
        return None
