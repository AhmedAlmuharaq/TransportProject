from __future__ import annotations
import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)

_WMO: dict[int, tuple[str, str]] = {
    0:  ("Clear",            "☀️"),
    1:  ("Mainly Clear",     "🌤"),
    2:  ("Partly Cloudy",    "⛅"),
    3:  ("Overcast",         "☁️"),
    45: ("Foggy",            "🌫"),
    48: ("Freezing Fog",     "🌫"),
    51: ("Light Drizzle",    "🌦"),
    53: ("Drizzle",          "🌦"),
    55: ("Heavy Drizzle",    "🌧"),
    61: ("Light Rain",       "🌧"),
    63: ("Rain",             "🌧"),
    65: ("Heavy Rain",       "🌧"),
    71: ("Light Snow",       "❄️"),
    73: ("Snow",             "❄️"),
    75: ("Heavy Snow",       "❄️"),
    80: ("Showers",          "🌧"),
    81: ("Rain Showers",     "🌧"),
    82: ("Heavy Showers",    "⛈"),
    95: ("Thunderstorm",     "⛈"),
    96: ("Thunderstorm",     "⛈"),
    99: ("Thunderstorm",     "⛈"),
}


def _wmo(code: int) -> tuple[str, str]:
    if code in _WMO:
        return _WMO[code]
    rounded = (code // 10) * 10
    return _WMO.get(rounded, ("Unknown", "🌡"))


async def get_weather(lat: float, lon: float) -> dict[str, Any]:
    """Fetch current weather from Open-Meteo (free, no key)."""
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&current=temperature_2m,weathercode,windspeed_10m"
        f"&timezone=auto"
    )
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(url)
            r.raise_for_status()
            data = r.json()
        cur  = data["current"]
        code = int(cur["weathercode"])
        desc, emoji = _wmo(code)
        return {
            "temp":        round(cur["temperature_2m"]),
            "windspeed":   round(cur["windspeed_10m"]),
            "weathercode": code,
            "description": desc,
            "emoji":       emoji,
        }
    except Exception as exc:
        logger.error("Weather error (%.3f,%.3f): %s", lat, lon, exc)
        return {"temp": 0, "windspeed": 0, "weathercode": 0, "description": "Unknown", "emoji": "🌡"}
