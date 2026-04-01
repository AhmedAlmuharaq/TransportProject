from __future__ import annotations
import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)
_UA = "IntelliTransport/1.0 (transport-project-academic)"


async def search_city(query: str, country: str = "fr", limit: int = 5) -> list[dict[str, Any]]:
    """Search cities/addresses using Nominatim OSM (free, no key)."""
    params = {
        "q": query,
        "countrycodes": country,
        "format": "json",
        "limit": limit,
        "addressdetails": 1,
    }
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(
                "https://nominatim.openstreetmap.org/search",
                params=params,
                headers={"User-Agent": _UA, "Accept-Language": "en"},
            )
            r.raise_for_status()
            items = r.json()
    except Exception as exc:
        logger.error("Nominatim error: %s", exc)
        return []

    results = []
    for item in items:
        addr = item.get("address", {})
        city = (
            addr.get("city") or addr.get("town") or addr.get("village")
            or addr.get("municipality") or item["display_name"].split(",")[0]
        )
        postcode = addr.get("postcode", "")
        dept     = addr.get("county") or addr.get("department") or ""
        region   = addr.get("state", "")
        code     = postcode[:2] if postcode else ""
        sub_parts = [f"{code} — {dept}" if (code and dept) else dept, region]
        sub = ", ".join(p for p in sub_parts if p)
        results.append({
            "name":      city,
            "full_name": item["display_name"],
            "sub":       sub,
            "lat":       float(item["lat"]),
            "lon":       float(item["lon"]),
            "type":      item.get("type", ""),
        })
    return results


async def reverse_geocode(lat: float, lon: float) -> str:
    """Return city name for coordinates."""
    try:
        async with httpx.AsyncClient(timeout=8) as client:
            r = await client.get(
                "https://nominatim.openstreetmap.org/reverse",
                params={"lat": lat, "lon": lon, "format": "json"},
                headers={"User-Agent": _UA},
            )
            d = r.json()
            addr = d.get("address", {})
            return (
                addr.get("city") or addr.get("town") or addr.get("village")
                or d["display_name"].split(",")[0]
            )
    except Exception:
        return f"{lat:.3f},{lon:.3f}"
