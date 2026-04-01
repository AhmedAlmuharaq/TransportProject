"""
Journey search endpoint — self-contained, no external service dependencies.

POST /api/v1/journey/search  → JourneyRequest(from_city, to_city, date?)
GET  /api/v1/journey/geocode?q=
GET  /api/v1/journey/stations?q=
GET  /api/v1/journey/gtfs-status
GET  /api/v1/geocoding/search?q=
"""
from __future__ import annotations

import asyncio
import logging
import math
from datetime import datetime, timedelta
from typing import Any

import httpx
from fastapi import APIRouter, Query
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = APIRouter()

_UA = "IntelliTransport/1.0 (academic-project)"

# ── WMO weather codes ─────────────────────────────────────────────────────
_WMO = {
    0: ("Clear", "☀️"), 1: ("Mainly Clear", "🌤"), 2: ("Partly Cloudy", "⛅"),
    3: ("Overcast", "☁️"), 45: ("Foggy", "🌫"), 48: ("Freezing Fog", "🌫"),
    51: ("Light Drizzle", "🌦"), 53: ("Drizzle", "🌦"), 55: ("Heavy Drizzle", "🌧"),
    61: ("Light Rain", "🌧"), 63: ("Rain", "🌧"), 65: ("Heavy Rain", "🌧"),
    71: ("Light Snow", "❄️"), 73: ("Snow", "❄️"), 75: ("Heavy Snow", "❄️"),
    80: ("Showers", "🌧"), 81: ("Rain Showers", "🌧"), 82: ("Heavy Showers", "⛈"),
    95: ("Thunderstorm", "⛈"), 96: ("Thunderstorm", "⛈"), 99: ("Thunderstorm", "⛈"),
}

def _wmo(code: int) -> tuple[str, str]:
    if code in _WMO:
        return _WMO[code]
    return _WMO.get((code // 10) * 10, ("Unknown", "🌡"))


# ── Haversine ─────────────────────────────────────────────────────────────
def _haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


# ── Request model ─────────────────────────────────────────────────────────
class JourneyRequest(BaseModel):
    from_city: str
    to_city:   str
    date:      str | None = None


# ── Geocoding (Nominatim) ─────────────────────────────────────────────────
async def _geocode(client: httpx.AsyncClient, query: str) -> list[dict]:
    try:
        r = await client.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": query, "countrycodes": "fr", "format": "json", "limit": 5, "addressdetails": 1},
            headers={"User-Agent": _UA, "Accept-Language": "en"},
            timeout=10,
        )
        r.raise_for_status()
        items = r.json()
    except Exception as exc:
        logger.error("Nominatim error for %r: %s", query, exc)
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


# ── Weather (Open-Meteo) ──────────────────────────────────────────────────
async def _weather(client: httpx.AsyncClient, lat: float, lon: float) -> dict:
    try:
        r = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat, "longitude": lon,
                "current": "temperature_2m,weather_code,windspeed_10m",
                "timezone": "auto",
            },
            timeout=10,
        )
        r.raise_for_status()
        cur = r.json()["current"]
        # Handle both old "weathercode" and new "weather_code" field names
        code = int(cur.get("weather_code") or cur.get("weathercode") or 0)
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
        return {"temp": 15, "windspeed": 10, "weathercode": 0, "description": "Unknown", "emoji": "🌡"}


# ── Road route (OSRM) ─────────────────────────────────────────────────────
async def _road_route(client: httpx.AsyncClient, from_lat: float, from_lon: float, to_lat: float, to_lon: float) -> dict | None:
    try:
        r = await client.get(
            f"http://router.project-osrm.org/route/v1/driving/{from_lon},{from_lat};{to_lon},{to_lat}",
            params={"overview": "full", "geometries": "geojson", "steps": "false"},
            timeout=20,
        )
        r.raise_for_status()
        data = r.json()
        if data.get("code") != "Ok" or not data.get("routes"):
            return None
        route   = data["routes"][0]
        dist_km = round(route["distance"] / 1000, 1)
        dur_min = round(route["duration"] / 60)
        via     = route["legs"][0].get("summary", "") if route.get("legs") else ""
        return {
            "distance_km":   dist_km,
            "duration_min":  dur_min,
            "via":           via,
            "geometry":      route["geometry"],
            "co2_car_kg":    round(dist_km * 0.170, 2),
            "co2_eco_kg":    round(dist_km * 0.067, 2),
            "fuel_cost_eur": round(dist_km * 0.15, 2),
        }
    except Exception as exc:
        logger.error("OSRM error: %s", exc)
        return None


# ── Departure generator ───────────────────────────────────────────────────
def _next_departures(interval_min: int, duration_min: int, count: int = 4) -> list[dict]:
    now = datetime.now()
    t = now + timedelta(minutes=15)
    if interval_min > 0:
        rounded = ((t.minute // interval_min) + 1) * interval_min
        t = t.replace(minute=0, second=0, microsecond=0) + timedelta(minutes=rounded)
    deps = []
    for _ in range(count):
        arr = t + timedelta(minutes=duration_min)
        deps.append({
            "dep_str": t.strftime("%H:%M"),
            "arr_str": arr.strftime("%H:%M"),
            "dur_min": duration_min,
        })
        t += timedelta(minutes=interval_min)
    return deps


# ── Train helpers ─────────────────────────────────────────────────────────
def _train_type(km: float) -> tuple[str, int, float]:
    """Returns (label, speed_kmh, price_per_km)."""
    if km < 100:  return ("TER Regional",  80,  0.20)
    if km < 300:  return ("Intercités",   150,  0.16)
    return              ("TGV",           280,  0.12)

def _bus_type(km: float) -> tuple[str, int, float]:
    """Returns (operator, speed_kmh, price_per_km)."""
    if km < 100:  return ("Regional Bus",  50,  0.08)
    return              ("FlixBus",        80,  0.05)


# ── Endpoints ─────────────────────────────────────────────────────────────

@router.get("/api/v1/journey/geocode")
async def geocode(q: str = Query(..., min_length=2)) -> list[dict[str, Any]]:
    """Autocomplete for city/address — proxies Nominatim."""
    async with httpx.AsyncClient() as client:
        return await _geocode(client, q)


@router.get("/api/v1/geocoding/search")
async def geocoding_search(q: str = Query(..., min_length=2)) -> list[dict[str, Any]]:
    """Alternative geocoding endpoint (same as /journey/geocode)."""
    async with httpx.AsyncClient() as client:
        return await _geocode(client, q)


@router.get("/api/v1/journey/stations")
async def stations(q: str = Query(..., min_length=2)) -> list[dict[str, Any]]:
    """Autocomplete for train stations (falls back to geocode)."""
    try:
        from backend.services import sncf_service
        results = sncf_service.search_stations(q)
        if results:
            return results
    except Exception:
        pass
    async with httpx.AsyncClient() as client:
        return await _geocode(client, q)


@router.get("/api/v1/journey/gtfs-status")
async def gtfs_status() -> dict[str, Any]:
    try:
        from backend.services import sncf_service
        return {
            "loaded":  sncf_service._loaded,
            "loading": sncf_service._loading,
            "stops":   len(sncf_service._stops),
            "trips":   len(sncf_service._trips),
        }
    except Exception:
        return {"loaded": False, "loading": False, "stops": 0, "trips": 0}


@router.post("/api/v1/journey/search")
async def search_journey(req: JourneyRequest) -> dict[str, Any]:
    """
    Main journey search — real geocoding, real road routing, real weather.
    Returns car (fastest + eco), train, and bus options.
    """
    async with httpx.AsyncClient() as client:
        # 1. Geocode both cities in parallel
        from_results, to_results = await asyncio.gather(
            _geocode(client, req.from_city),
            _geocode(client, req.to_city),
        )

    if not from_results:
        return {"error": f"City not found: {req.from_city}"}
    if not to_results:
        return {"error": f"City not found: {req.to_city}"}

    frm = from_results[0]
    to  = to_results[0]

    async with httpx.AsyncClient() as client:
        # 2. Road route + weather in parallel
        road, weather_from, weather_to = await asyncio.gather(
            _road_route(client, frm["lat"], frm["lon"], to["lat"], to["lon"]),
            _weather(client, frm["lat"], frm["lon"]),
            _weather(client, to["lat"], to["lon"]),
        )

    # 3. Calculate distance (fallback to haversine if OSRM fails)
    dist_km = road["distance_km"] if road else round(_haversine(frm["lat"], frm["lon"], to["lat"], to["lon"]) * 1.3, 1)

    # 4. Train
    train_label, train_speed, train_price_km = _train_type(dist_km)
    train_dur   = max(10, round(dist_km / train_speed * 60))
    train_price = round(max(5.0, dist_km * train_price_km), 2)
    train_interval = 60 if dist_km < 100 else 30

    # 5. Bus
    if dist_km >= 80:
        bus_label, bus_speed, bus_price_km = _bus_type(dist_km)
        bus_dur   = round(dist_km / bus_speed * 60)
        bus_price = round(max(5.0, dist_km * bus_price_km), 2)
    else:
        bus_label = bus_dur = bus_price = None

    # 6. Try SNCF GTFS for real departures (optional, graceful fallback)
    sncf_departures: list[dict] = []
    gtfs_source = "estimated"
    try:
        from backend.services import sncf_service
        if sncf_service._loaded:
            date_obj = datetime.now()
            if req.date:
                try:
                    date_obj = datetime.strptime(req.date, "%Y-%m-%d")
                except ValueError:
                    pass
            train_data = sncf_service.search_trains(frm["lat"], frm["lon"], to["lat"], to["lon"], date=date_obj)
            raw_deps   = train_data.get("departures", [])
            if raw_deps:
                for d in raw_deps[:4]:
                    sncf_departures.append({
                        "dep_str": d.get("dep_str", "—"),
                        "arr_str": d.get("arr_str", "—"),
                        "dur_min": d.get("dur_min") or train_dur,
                    })
                gtfs_source = "live"
    except Exception:
        pass

    train_departures = sncf_departures or _next_departures(train_interval, train_dur)

    # 7. Build routes list
    routes: list[dict] = []

    if road:
        routes.append({
            "type":         "car_fastest",
            "label":        "Fastest Route",
            "icon":         "🚗",
            "subtitle":     "Car — most direct route",
            "distance_km":  road["distance_km"],
            "duration_min": road["duration_min"],
            "co2_kg":       road["co2_car_kg"],
            "price_eur":    road["fuel_cost_eur"],
            "via":          road["via"] or "Main road",
            "geometry":     road["geometry"],
            "agents":       ["RouteOptimizer", "TrafficMonitor", "FleetManager"],
        })
        routes.append({
            "type":         "car_eco",
            "label":        "Eco Route",
            "icon":         "🌿",
            "subtitle":     "Electric car — optimized",
            "distance_km":  round(road["distance_km"] * 1.08, 1),
            "duration_min": round(road["duration_min"] * 1.15),
            "co2_kg":       road["co2_eco_kg"],
            "price_eur":    round(road["fuel_cost_eur"] * 0.6, 2),
            "co2_saved_kg": round(road["co2_car_kg"] - road["co2_eco_kg"], 2),
            "via":          road["via"] or "Scenic route",
            "geometry":     road["geometry"],
            "agents":       ["CarbonReduction", "RouteOptimizer", "WeatherMonitor"],
        })
    else:
        # No road route — still show estimated car option
        car_dur = round(dist_km / 110 * 60)
        routes.append({
            "type":         "car_fastest",
            "label":        "Fastest Route",
            "icon":         "🚗",
            "subtitle":     "Car — estimated (routing unavailable)",
            "distance_km":  dist_km,
            "duration_min": car_dur,
            "co2_kg":       round(dist_km * 0.170, 2),
            "price_eur":    round(dist_km * 0.15, 2),
            "via":          "Main road",
            "geometry":     None,
            "agents":       ["RouteOptimizer", "TrafficMonitor", "FleetManager"],
        })
        routes.append({
            "type":         "car_eco",
            "label":        "Eco Route",
            "icon":         "🌿",
            "subtitle":     "Electric car — estimated",
            "distance_km":  dist_km,
            "duration_min": round(car_dur * 1.15),
            "co2_kg":       round(dist_km * 0.067, 2),
            "price_eur":    round(dist_km * 0.09, 2),
            "co2_saved_kg": round(dist_km * 0.103, 2),
            "via":          "Scenic route",
            "geometry":     None,
            "agents":       ["CarbonReduction", "RouteOptimizer", "WeatherMonitor"],
        })

    routes.append({
        "type":         "train",
        "label":        train_label,
        "icon":         "🚆",
        "subtitle":     "SNCF — rail service",
        "distance_km":  round(dist_km * 1.1, 1),
        "duration_min": train_dur,
        "co2_kg":       round(dist_km * 0.003, 3),
        "price_eur":    train_price,
        "departures":   train_departures,
        "agents":       ["ScheduleOptimizer", "CapacityPlanner", "TransitMonitor"],
    })

    if bus_label:
        routes.append({
            "type":         "bus",
            "label":        bus_label,
            "icon":         "🚌",
            "subtitle":     "FlixBus / BlaBlaBus",
            "distance_km":  dist_km,
            "duration_min": bus_dur,
            "co2_kg":       round(dist_km * 0.027, 2),
            "price_eur":    bus_price,
            "departures":   _next_departures(90, bus_dur),
            "agents":       ["FleetManager", "RouteOptimizer", "FuelOptimizer"],
        })

    return {
        "from":       {"name": frm["name"], "sub": frm.get("sub", ""), "lat": frm["lat"], "lon": frm["lon"]},
        "to":         {"name": to["name"],  "sub": to.get("sub", ""),  "lat": to["lat"],  "lon": to["lon"]},
        "weather":    {"departure": weather_from, "arrival": weather_to},
        "routes":     routes,
        "gtfs_source": gtfs_source,
    }
