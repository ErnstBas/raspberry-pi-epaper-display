# Raspberry Pi E-Paper Display Manager

A modular Python application for a Raspberry Pi with a Waveshare 7.5-inch V2 e-paper display (800 × 480).

The project aims to provide a rotating dashboard of useful information, with each page independently responsible for retrieving and rendering its own data.

## Current features

- Aircraft tracking around Pesaro, Italy.
- Live aircraft positions using [ADSB.lol](https://adsb.lol/).
- Flight route information using ADSBDB.
- Custom map background.
- Automatic display updates.
- systemd service for automatic startup.

## Planned features

- Weather information.
- Italian Rai Televideo.
- Dutch NOS Teletekst.
- Train arrivals at Pesaro station.
- Currently playing information from MPD and Spotify.
- Configurable page carousel.

## Technology

- Python
- Pillow
- Requests
- Waveshare e-paper driver
- Raspberry Pi GPIO and SPI
- systemd

## Project status

Under active development. The aircraft tracking page is operational; additional pages and the carousel are being developed.

## Hardware

- Raspberry Pi
- Waveshare 7.5-inch V2 e-paper display
- 800 × 480 resolution

