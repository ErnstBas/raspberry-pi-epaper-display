"""Retrieve currently playing information from Spotify or MPD."""

import json
import logging
import socket
from pathlib import Path

logger = logging.getLogger(__name__)

SPOTIFY_STATUS = Path("/run/raspotify/now-playing.json")
MPD_HOST = "127.0.0.1"
MPD_PORT = 6600


def get_spotify():
    """Return Spotify metadata if Spotify is playing."""
    try:
        status = json.loads(SPOTIFY_STATUS.read_text())

        if status.get("playing"):
            return status

    except (OSError, ValueError) as error:
        logger.debug("Spotify status unavailable: %s", error)

    return None


def mpd_command(command):
    """Send one command to MPD and return its response."""
    with socket.create_connection(
        (MPD_HOST, MPD_PORT), timeout=3
    ) as connection:
        connection.settimeout(3)
        stream = connection.makefile("r", encoding="utf-8")

        greeting = stream.readline()
        if not greeting.startswith("OK MPD"):
            return []

        connection.sendall(f"{command}\n".encode())

        response = []
        for line in stream:
            line = line.rstrip("\n")

            if line == "OK":
                break

            if line.startswith("ACK"):
                return []

            response.append(line)

        return response


def parse_mpd_response(lines):
    """Convert MPD key/value responses into a dictionary."""
    result = {}

    for line in lines:
        if ": " in line:
            key, value = line.split(": ", 1)
            result.setdefault(key, []).append(value)

    return result


def get_mpd():
    """Return MPD metadata if MPD is playing."""
    try:
        status = parse_mpd_response(mpd_command("status"))

        if status.get("state", [""])[0] != "play":
            return None

        song = parse_mpd_response(mpd_command("currentsong"))

        def first(key):
            return song.get(key, [""])[0]

        return {
            "source": "MPD",
            "playing": True,
            "station": first("Name"),
            "title": first("Title"),
            "artist": ", ".join(song.get("Artist", [])),
            "album": first("Album"),
            "composer": first("Composer"),
            "file": first("file"),
        }

    except (OSError, socket.timeout) as error:
        logger.debug("MPD unavailable: %s", error)

    return None


def get_now_playing():
    """Return the active music source, or None if nothing is playing."""
    spotify = get_spotify()

    if spotify:
        return spotify

    return get_mpd()
