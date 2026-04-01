"""
SNCF GTFS service — downloads and parses official SNCF open data.

GTFS ZIP: https://eu.ftp.opendatasoft.com/sncf/plandata/Export_OpenData_SNCF_GTFS_NewTripId.zip
Cached locally in backend/data/sncf_gtfs/
"""
from __future__ import annotations

import io
import logging
import math
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import httpx

logger = logging.getLogger(__name__)

_GTFS_URL  = "https://eu.ftp.opendatasoft.com/sncf/plandata/Export_OpenData_SNCF_GTFS_NewTripId.zip"
_CACHE_DIR = Path(__file__).parent.parent / "data" / "sncf_gtfs"

# In-memory store — populated by load_gtfs()
_stops:      dict[str, dict] = {}   # stop_id → {name, lat, lon}
_stop_index: list[dict]       = []  # [{stop_id, name, lat, lon}] for geo search
_trips:      dict[str, dict] = {}   # trip_id → {route_id, service_id, headsign}
_routes:     dict[str, dict] = {}   # route_id → {short_name, long_name, route_type}
_calendar:   dict[str, dict] = {}   # service_id → {mon..sun, start, end}
_stop_times: dict[str, list] = {}   # stop_id → [{trip_id, dep, arr, seq}]
_trip_stops: dict[str, list] = {}   # trip_id → [stop_id ordered]

_loaded = False
_loading = False


# ── Haversine distance ────────────────────────────────────────────────────
def _haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = math.sin(d_lat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _nearest_stop(lat: float, lon: float, max_dist_km: float = 50) -> dict | None:
    best, best_d = None, float("inf")
    for s in _stop_index:
        d = _haversine(lat, lon, s["lat"], s["lon"])
        if d < best_d:
            best_d, best = d, s
    if best and best_d <= max_dist_km:
        return best
    return None


# ── Download & parse ──────────────────────────────────────────────────────
def _parse_time(t: str) -> int:
    """Convert HH:MM:SS (may exceed 24h) to total minutes."""
    parts = t.strip().split(":")
    return int(parts[0]) * 60 + int(parts[1])


def _fmt_time(minutes: int) -> str:
    h = (minutes // 60) % 24
    m = minutes % 60
    return f"{h:02d}:{m:02d}"


async def load_gtfs(force: bool = False) -> bool:
    """Download + parse SNCF GTFS. Returns True on success."""
    global _loaded, _loading
    if _loaded:
        return True
    if _loading:
        return False
    _loading = True

    zip_path = _CACHE_DIR / "sncf_gtfs.zip"
    _CACHE_DIR.mkdir(parents=True, exist_ok=True)

    # Download if not cached
    if not zip_path.exists() or force:
        logger.info("Downloading SNCF GTFS (~60MB)…")
        try:
            async with httpx.AsyncClient(timeout=120, follow_redirects=True) as client:
                async with client.stream("GET", _GTFS_URL) as resp:
                    resp.raise_for_status()
                    total = int(resp.headers.get("content-length", 0))
                    got   = 0
                    with open(zip_path, "wb") as f:
                        async for chunk in resp.aiter_bytes(chunk_size=1 << 20):
                            f.write(chunk)
                            got += len(chunk)
                            if total:
                                pct = got * 100 // total
                                if pct % 10 == 0:
                                    logger.info("SNCF GTFS download: %d%%", pct)
            logger.info("SNCF GTFS downloaded: %.1f MB", zip_path.stat().st_size / 1e6)
        except Exception as exc:
            logger.error("SNCF GTFS download failed: %s", exc)
            _loading = False
            return False

    # Parse
    logger.info("Parsing SNCF GTFS…")
    try:
        _parse_gtfs_zip(zip_path)
        _loaded = True
        _loading = False
        logger.info(
            "SNCF GTFS loaded: %d stops, %d trips, %d routes",
            len(_stops), len(_trips), len(_routes),
        )
        return True
    except Exception as exc:
        logger.error("SNCF GTFS parse failed: %s", exc)
        _loading = False
        return False


def _parse_gtfs_zip(zip_path: Path) -> None:
    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()
        logger.info("GTFS zip contains: %s", names)

        # stops.txt
        with zf.open(_find(names, "stops.txt")) as f:
            _parse_stops(f)

        # routes.txt
        with zf.open(_find(names, "routes.txt")) as f:
            _parse_routes(f)

        # trips.txt
        with zf.open(_find(names, "trips.txt")) as f:
            _parse_trips(f)

        # calendar.txt (optional — may use calendar_dates only)
        cal_file = _find(names, "calendar.txt", required=False)
        if cal_file:
            with zf.open(cal_file) as f:
                _parse_calendar(f)

        # stop_times.txt — largest file, parse carefully
        with zf.open(_find(names, "stop_times.txt")) as f:
            _parse_stop_times(f)


def _find(names: list[str], filename: str, required: bool = True) -> str:
    for n in names:
        if n.endswith(filename):
            return n
    if required:
        raise FileNotFoundError(f"{filename} not found in GTFS ZIP")
    return ""


def _csv_rows(f: Any) -> tuple[list[str], list[list[str]]]:
    text   = io.TextIOWrapper(f, encoding="utf-8-sig")
    lines  = text.read().splitlines()
    header = [h.strip() for h in lines[0].split(",")]
    rows   = [line.split(",") for line in lines[1:] if line.strip()]
    return header, rows


def _idx(header: list[str], *keys: str) -> int:
    for k in keys:
        if k in header:
            return header.index(k)
    raise KeyError(f"None of {keys} found in {header}")


def _parse_stops(f: Any) -> None:
    header, rows = _csv_rows(f)
    id_i   = _idx(header, "stop_id")
    name_i = _idx(header, "stop_name")
    lat_i  = _idx(header, "stop_lat")
    lon_i  = _idx(header, "stop_lon")
    for row in rows:
        if len(row) <= max(id_i, name_i, lat_i, lon_i):
            continue
        try:
            stop_id = row[id_i].strip()
            lat     = float(row[lat_i].strip())
            lon     = float(row[lon_i].strip())
            name    = row[name_i].strip().strip('"')
            if lat == 0 and lon == 0:
                continue
            _stops[stop_id]    = {"name": name, "lat": lat, "lon": lon}
            _stop_index.append({"stop_id": stop_id, "name": name, "lat": lat, "lon": lon})
        except (ValueError, IndexError):
            continue


def _parse_routes(f: Any) -> None:
    header, rows = _csv_rows(f)
    id_i    = _idx(header, "route_id")
    short_i = _idx(header, "route_short_name")
    long_i  = _idx(header, "route_long_name")
    type_i  = _idx(header, "route_type")
    for row in rows:
        try:
            _routes[row[id_i].strip()] = {
                "short_name":  row[short_i].strip().strip('"'),
                "long_name":   row[long_i].strip().strip('"'),
                "route_type":  int(row[type_i].strip()),
            }
        except (ValueError, IndexError):
            continue


def _parse_trips(f: Any) -> None:
    header, rows = _csv_rows(f)
    id_i    = _idx(header, "trip_id")
    rid_i   = _idx(header, "route_id")
    svc_i   = _idx(header, "service_id")
    head_i  = _idx(header, "trip_headsign") if "trip_headsign" in header else -1
    for row in rows:
        try:
            _trips[row[id_i].strip()] = {
                "route_id":   row[rid_i].strip(),
                "service_id": row[svc_i].strip(),
                "headsign":   row[head_i].strip().strip('"') if head_i >= 0 and len(row) > head_i else "",
            }
        except (ValueError, IndexError):
            continue


def _parse_calendar(f: Any) -> None:
    days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    header, rows = _csv_rows(f)
    svc_i  = _idx(header, "service_id")
    day_ix = [header.index(d) if d in header else -1 for d in days]
    start_i = _idx(header, "start_date")
    end_i   = _idx(header, "end_date")
    for row in rows:
        try:
            svc = row[svc_i].strip()
            _calendar[svc] = {
                "days":  [bool(int(row[i])) if i >= 0 and len(row) > i else False for i in day_ix],
                "start": row[start_i].strip(),
                "end":   row[end_i].strip(),
            }
        except (ValueError, IndexError):
            continue


def _parse_stop_times(f: Any) -> None:
    """Parse stop_times.txt — potentially millions of rows, memory-efficient."""
    text   = io.TextIOWrapper(f, encoding="utf-8-sig")
    header_line = text.readline().strip()
    header = [h.strip() for h in header_line.split(",")]

    trip_i = _idx(header, "trip_id")
    arr_i  = _idx(header, "arrival_time")
    dep_i  = _idx(header, "departure_time")
    stop_i = _idx(header, "stop_id")
    seq_i  = _idx(header, "stop_sequence")

    count = 0
    for line in text:
        if not line.strip():
            continue
        row = line.split(",")
        try:
            trip_id = row[trip_i].strip()
            stop_id = row[stop_i].strip()
            dep     = _parse_time(row[dep_i].strip())
            arr     = _parse_time(row[arr_i].strip())
            seq     = int(row[seq_i].strip())

            entry = {"trip_id": trip_id, "dep": dep, "arr": arr, "seq": seq}

            if stop_id not in _stop_times:
                _stop_times[stop_id] = []
            _stop_times[stop_id].append(entry)

            if trip_id not in _trip_stops:
                _trip_stops[trip_id] = []
            _trip_stops[trip_id].append((seq, stop_id))
        except (ValueError, IndexError):
            pass
        count += 1
        if count % 500_000 == 0:
            logger.info("  Parsed %d stop_times rows…", count)

    # Sort trip_stops by sequence
    for tid in _trip_stops:
        _trip_stops[tid].sort(key=lambda x: x[0])

    logger.info("Parsed %d stop_times rows total", count)


# ── Search ────────────────────────────────────────────────────────────────

def _is_service_active(service_id: str, date: datetime) -> bool:
    if service_id not in _calendar:
        return True   # assume active if no calendar entry
    cal  = _calendar[service_id]
    dow  = date.weekday()   # 0=Mon … 6=Sun
    sdate = cal["start"]
    edate = cal["end"]
    date_str = date.strftime("%Y%m%d")
    if date_str < sdate or date_str > edate:
        return False
    return cal["days"][dow]


def search_trains(
    from_lat: float, from_lon: float,
    to_lat: float,   to_lon: float,
    date: datetime | None = None,
    limit: int = 5,
) -> dict[str, Any]:
    """
    Find SNCF trains between two GPS points.
    Returns dict with stops info + list of departures.
    """
    if not _loaded:
        return _fallback_trains(from_lat, from_lon, to_lat, to_lon, date)

    from_stop = _nearest_stop(from_lat, from_lon)
    to_stop   = _nearest_stop(to_lat, to_lon)

    if not from_stop or not to_stop:
        logger.warning("No SNCF stop found near coords")
        return _fallback_trains(from_lat, from_lon, to_lat, to_lon, date)

    if date is None:
        date = datetime.now()

    # Find trips that serve from_stop before to_stop on given date
    from_trips: dict[str, int] = {}   # trip_id → departure minutes
    for entry in _stop_times.get(from_stop["stop_id"], []):
        trip_id = entry["trip_id"]
        trip    = _trips.get(trip_id)
        if trip and _is_service_active(trip["service_id"], date):
            from_trips[trip_id] = entry["dep"]

    results = []
    for trip_id, dep_min in from_trips.items():
        # Check if this trip also serves to_stop with higher sequence
        from_seq = None
        to_seq   = None
        arr_min  = None

        for seq, sid in _trip_stops.get(trip_id, []):
            if sid == from_stop["stop_id"] and from_seq is None:
                from_seq = seq
            if sid == to_stop["stop_id"] and from_seq is not None:
                to_seq  = seq
                # Find arrival time at to_stop
                for entry in _stop_times.get(sid, []):
                    if entry["trip_id"] == trip_id and entry["seq"] == seq:
                        arr_min = entry["arr"]
                        break
                break

        if to_seq is None or from_seq is None or to_seq <= from_seq:
            continue

        # Build intermediate stops
        stops_between = []
        for seq, sid in _trip_stops.get(trip_id, []):
            if from_seq <= seq <= to_seq and sid in _stops:
                stops_between.append(_stops[sid]["name"])

        trip    = _trips[trip_id]
        route   = _routes.get(trip["route_id"], {})
        rtype   = route.get("route_type", 2)
        label   = _route_label(route.get("short_name", ""), rtype)
        dur_min = (arr_min - dep_min) if arr_min else None

        results.append({
            "trip_id":    trip_id,
            "dep_min":    dep_min,
            "arr_min":    arr_min,
            "dep_str":    _fmt_time(dep_min),
            "arr_str":    _fmt_time(arr_min) if arr_min else "—",
            "dur_min":    dur_min,
            "label":      label,
            "headsign":   trip["headsign"],
            "stops":      stops_between,
        })

    # Sort by departure time (after now)
    now_min = date.hour * 60 + date.minute
    results.sort(key=lambda r: (r["dep_min"] < now_min, r["dep_min"]))
    results = results[:limit]

    dist_km = _haversine(from_lat, from_lon, to_lat, to_lon) * 1.3
    price   = _train_price(dist_km)

    return {
        "from_stop": from_stop,
        "to_stop":   to_stop,
        "departures": results,
        "distance_km": round(dist_km, 1),
        "price_eur":   price,
    }


def _route_label(short: str, rtype: int) -> str:
    s = short.upper()
    if "TGV" in s:
        return "TGV"
    if "TER" in s:
        return "TER Regional"
    if "INT" in s or "IC" in s:
        return "Intercités"
    if rtype == 2:
        return "SNCF Rail"
    return short or "Train"


def _train_price(km: float) -> float:
    if km < 50:   return round(km * 0.22, 2)
    if km < 100:  return round(km * 0.20, 2)
    if km < 200:  return round(km * 0.18, 2)
    if km < 400:  return round(km * 0.15, 2)
    return round(km * 0.12, 2)


# ── Fallback (no GTFS loaded) ─────────────────────────────────────────────

_KNOWN_STOPS: list[dict] = [
    {"name": "Paris Gare de Lyon",   "lat": 48.8449, "lon": 2.3734},
    {"name": "Paris Montparnasse",   "lat": 48.8409, "lon": 2.3200},
    {"name": "Paris Gare du Nord",   "lat": 48.8800, "lon": 2.3550},
    {"name": "Lyon Part-Dieu",       "lat": 45.7605, "lon": 4.8607},
    {"name": "Marseille St-Charles", "lat": 43.2965, "lon": 5.3811},
    {"name": "Bordeaux St-Jean",     "lat": 44.8378, "lon": -0.5792},
    {"name": "Toulouse Matabiau",    "lat": 43.6110, "lon": 1.4530},
    {"name": "Strasbourg",           "lat": 48.5848, "lon": 7.7354},
    {"name": "Nice Ville",           "lat": 43.7102, "lon": 7.2620},
    {"name": "Nantes",               "lat": 47.2184, "lon": -1.5536},
    {"name": "Rennes",               "lat": 48.1034, "lon": -1.6722},
    {"name": "Lille Flandres",       "lat": 50.6369, "lon": 3.0696},
    {"name": "Mulhouse Ville",       "lat": 47.7466, "lon": 7.3351},
    {"name": "Montbéliard",          "lat": 47.5073, "lon": 6.7990},
    {"name": "Belfort",              "lat": 47.6382, "lon": 6.8634},
    {"name": "Besançon Viotte",      "lat": 47.2378, "lon": 6.0233},
    {"name": "Dijon-Ville",          "lat": 47.3220, "lon": 5.0415},
    {"name": "Grenoble",             "lat": 45.1900, "lon": 5.7167},
    {"name": "Metz-Ville",           "lat": 49.1091, "lon": 6.1764},
    {"name": "Nancy",                "lat": 48.6880, "lon": 6.1740},
]


def _fallback_trains(from_lat: float, from_lon: float, to_lat: float, to_lon: float, date: datetime | None) -> dict:
    """Generate realistic mock train data when GTFS not loaded."""
    from_stop = min(_KNOWN_STOPS, key=lambda s: _haversine(from_lat, from_lon, s["lat"], s["lon"]))
    to_stop   = min(_KNOWN_STOPS, key=lambda s: _haversine(to_lat,   to_lon,   s["lat"], s["lon"]))
    dist_km   = _haversine(from_lat, from_lon, to_lat, to_lon) * 1.25
    speed     = 200 if dist_km > 300 else (130 if dist_km > 100 else 90)
    dur_min   = int(dist_km / speed * 60)
    interval  = 75 if speed < 150 else 45
    label     = "TGV" if speed >= 200 else ("Intercités" if speed >= 130 else "TER Regional")

    now = date or datetime.now()
    base_min = now.hour * 60 + now.minute + 20
    departures = []
    for i in range(4):
        dep = base_min + i * interval
        arr = dep + dur_min
        departures.append({
            "dep_str":  _fmt_time(dep),
            "arr_str":  _fmt_time(arr),
            "dur_min":  dur_min,
            "label":    label,
            "headsign": to_stop["name"],
            "stops":    [from_stop["name"], to_stop["name"]],
        })

    return {
        "from_stop":   {**from_stop, "stop_id": "mock"},
        "to_stop":     {**to_stop,   "stop_id": "mock"},
        "departures":  departures,
        "distance_km": round(dist_km, 1),
        "price_eur":   _train_price(dist_km),
        "source":      "estimated",
    }


def search_stations(query: str, limit: int = 8) -> list[dict]:
    """Autocomplete stations from loaded GTFS or fallback list."""
    q = query.lower()
    if _loaded and _stop_index:
        matches = [s for s in _stop_index if q in s["name"].lower()][:limit]
        return matches
    return [s for s in _KNOWN_STOPS if q in s["name"].lower()][:limit]
