from __future__ import annotations
from datetime import datetime, timedelta
from typing import Any


def _add_minutes(hhmm: str, minutes: int) -> str:
    h, m = map(int, hhmm.split(":"))
    total = h * 60 + m + minutes
    return f"{(total // 60) % 24:02d}:{total % 60:02d}"


def get_coach_routes(
    from_city: str,
    to_city: str,
    distance_km: float,
    date: datetime | None = None,
) -> list[dict[str, Any]]:
    """
    FlixBus / BlaBlaBus mock data — realistic for France.
    No official free API exists for long-distance coaches.
    """
    if distance_km < 80:
        return []   # FlixBus doesn't operate very short routes

    base_price  = max(5.0, distance_km * 0.05)
    duration_min = int(distance_km / 80 * 60)

    # Typical daily departures
    if distance_km < 200:
        times = ["07:00", "11:30", "16:00", "19:30"]
    elif distance_km < 400:
        times = ["06:30", "10:00", "14:30", "18:00", "22:00"]
    else:
        times = ["06:00", "09:30", "14:00", "18:30", "22:30"]

    # Filter to times after now + 30 min
    now = date or datetime.now()
    now_min = now.hour * 60 + now.minute + 30

    results = []
    for t in times:
        h, m = map(int, t.split(":"))
        dep_min = h * 60 + m
        if dep_min < now_min:
            continue
        arr = _add_minutes(t, duration_min)
        results.append({
            "operator":    "FlixBus",
            "departure":   t,
            "arrival":     arr,
            "duration_min": duration_min,
            "price_eur":   round(base_price + (len(results) * 2), 2),   # earlier = cheaper
            "co2_kg":      round(distance_km * 0.027, 2),
        })

    # Ensure at least 3 options (wrap around to next day)
    if len(results) < 3:
        for t in times:
            if len(results) >= 3:
                break
            arr = _add_minutes(t, duration_min)
            results.append({
                "operator":    "BlaBlaBus",
                "departure":   t,
                "arrival":     arr,
                "duration_min": duration_min,
                "price_eur":   round(base_price * 0.9, 2),
                "co2_kg":      round(distance_km * 0.027, 2),
            })

    return results[:4]
