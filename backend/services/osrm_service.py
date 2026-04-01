from __future__ import annotations
import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)
_BASE = "http://router.project-osrm.org/route/v1"


async def get_road_route(
    from_lat: float, from_lon: float,
    to_lat: float,   to_lon: float,
    mode: str = "driving",
) -> dict[str, Any] | None:
    """
    Call public OSRM server for road routing.
    Returns distance, duration, GeoJSON geometry and costs.
    """
    url = (
        f"{_BASE}/{mode}/"
        f"{from_lon},{from_lat};{to_lon},{to_lat}"
        f"?overview=full&geometries=geojson&steps=false"
    )
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(url)
            r.raise_for_status()
            data = r.json()

        if data.get("code") != "Ok" or not data.get("routes"):
            logger.warning("OSRM returned no routes: %s", data.get("code"))
            return None

        route      = data["routes"][0]
        dist_km    = round(route["distance"] / 1000, 1)
        dur_min    = round(route["duration"] / 60)
        via        = route["legs"][0].get("summary", "") if route.get("legs") else ""

        return {
            "distance_km":  dist_km,
            "duration_min": dur_min,
            "via":          via,
            "geometry":     route["geometry"],          # GeoJSON LineString
            "co2_car_kg":   round(dist_km * 0.170, 2),  # average petrol car
            "co2_eco_kg":   round(dist_km * 0.067, 2),  # electric car
            "fuel_cost_eur": round(dist_km * 0.15, 2),
        }
    except Exception as exc:
        logger.error("OSRM error: %s", exc)
        return None
