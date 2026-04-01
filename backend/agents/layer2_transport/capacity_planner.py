from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class CapacityPlannerAgent(BaseAgent):
    name = "CapacityPlanner"
    layer = 2

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        crowd = state.get("crowd_density_data") or {}
        hubs = crowd.get("hubs", [])

        high_demand = [
            {"hub": h["name"], "density_pct": h["density_pct"],
             "recommended_vehicles": max(1, int(h["density_pct"] / 20))}
            for h in hubs if h.get("density_pct", 0) > 60
        ]
        avg_recommended_capacity = round(
            sum(h["density_pct"] for h in hubs) / max(1, len(hubs)) * 1.2, 1
        ) if hubs else 80.0

        return {
            "capacity_plan": {
                "high_demand_zones": high_demand,
                "recommended_capacity_pct": min(100, avg_recommended_capacity),
                "timestamp": self._now(),
            }
        }
