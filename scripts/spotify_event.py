#!/usr/bin/env python3

import json
import os
import tempfile

STATUS_FILE = "/run/raspotify/now-playing.json"


def write_status(data):
    """Atomically write playback status for the display manager."""
    directory = os.path.dirname(STATUS_FILE)

    fd, temporary_file = tempfile.mkstemp(dir=directory)

    try:
        with os.fdopen(fd, "w") as file:
            json.dump(data, file, ensure_ascii=False)
            file.write("\n")

        os.chmod(temporary_file, 0o644)
        os.replace(temporary_file, STATUS_FILE)

    finally:
        if os.path.exists(temporary_file):
            os.unlink(temporary_file)


event = os.environ.get("PLAYER_EVENT", "")

if event == "track_changed":
    status = {
        "source": "Spotify",
        "playing": False,
        "title": os.environ.get("NAME", ""),
        "artist": os.environ.get("ARTISTS", ""),
        "album": os.environ.get("ALBUM", ""),
        "item_type": os.environ.get("ITEM_TYPE", ""),
        "show": os.environ.get("SHOW_NAME", ""),
        "uri": os.environ.get("URI", ""),
    }

    write_status(status)

elif event == "playing":
    status = {
        "source": "Spotify",
        "playing": True,
    }

    # Preserve the metadata from the previous track-change event.
    try:
        with open(STATUS_FILE, "r") as file:
            status.update(json.load(file))
    except (OSError, ValueError):
        pass

    status["playing"] = True
    write_status(status)

elif event in ("paused", "stopped", "session_disconnected"):
    write_status({
        "source": "Spotify",
        "playing": False,
    })
