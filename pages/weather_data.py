"""Retrieve weather data from Open-Meteo."""

import logging

import requests


logger = logging.getLogger(__name__)

LATITUDE = 43.91
LONGITUDE = 12.91

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Thunderstorm with heavy hail",
}


def get_weather():
    """Retrieve current conditions and a five-day forecast."""

    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "current": (
            "temperature_2m,relative_humidity_2m,"
            "apparent_temperature,is_day,precipitation,"
            "weather_code,wind_speed_10m,wind_direction_10m"
        ),
        "daily": (
            "weather_code,temperature_2m_max,"
            "temperature_2m_min,precipitation_probability_max"
        ),
        "timezone": "Europe/Rome",
        "forecast_days": 5,
    }

    try:
        response = requests.get(
            WEATHER_URL,
            params=params,
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

    except requests.RequestException:
        logger.exception("Could not retrieve weather data.")
        raise

    current = data["current"]
    daily = data["daily"]

    forecast = []

    for index, date in enumerate(daily["time"]):
        code = daily["weather_code"][index]

        forecast.append({
            "date": date,
            "description": WEATHER_CODES.get(code, "Unknown"),
            "code": code,
            "maximum": daily["temperature_2m_max"][index],
            "minimum": daily["temperature_2m_min"][index],
            "precipitation_probability": (
                daily["precipitation_probability_max"][index]
            ),
        })

    return {
        "temperature": current["temperature_2m"],
        "feels_like": current["apparent_temperature"],
        "humidity": current["relative_humidity_2m"],
        "wind_speed": current["wind_speed_10m"],
        "wind_direction": current["wind_direction_10m"],
        "precipitation": current["precipitation"],
        "is_day": current["is_day"],
        "description": WEATHER_CODES.get(
            current["weather_code"], "Unknown"
        ),
        "weather_code": current["weather_code"],
        "time": current["time"],
        "forecast": forecast,
    }
