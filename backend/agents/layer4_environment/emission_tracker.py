from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class EmissionTrackerAgent(BaseAgent):
    name = "EmissionTracker"
    layer = 4

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        fleet_plan = state.get("fleet_management_plan") or {}
        fuel_plan = state.get("fuel_optimization_plan") or {}

        dispatches = len(fleet_plan.get("dispatches", []))
        fuel_saved = fuel_plan.get("savings_liters", 0)

        # Avg emission factor: 2.68 kg CO2 per liter of diesel
        co2_total = round(dispatches * random.uniform(50, 120), 2)
        co2_saved = round(fuel_saved * 2.68, 2)

        hotspots = [
            {"location": loc, "lat": lat, "lon": lon,
             "co2_kg_h": round(random.uniform(10, 80), 2)}
            for loc, lat, lon in [
                ("Ring Road North", 48.92, 2.35),
                ("Airport Approach", 49.00, 2.54),
                ("Motorway Junction", 48.87, 2.28),
            ]
        ]

        return {
            "emission_tracking_data": {
                "co2_kg_total": co2_total,
                "co2_saved_kg": co2_saved,
                "hotspots": hotspots,
                "timestamp": self._now(),
            }
        }
