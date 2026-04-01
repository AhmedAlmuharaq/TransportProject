from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class FleetManagerAgent(BaseAgent):
    name = "FleetManager"
    layer = 2

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        crowd = state.get("crowd_density_data") or {}
        high_density_hubs = [
            h for h in crowd.get("hubs", []) if h.get("density_pct", 0) > 70
        ]

        dispatches = [
            {"vehicle_id": f"BUS-{100+i}", "destination": hub["name"],
             "eta_min": random.randint(3, 15), "capacity": random.randint(40, 80)}
            for i, hub in enumerate(high_density_hubs[:4])
        ]
        recalled = [f"BUS-{200+i}" for i in range(random.randint(0, 3))]

        return {
            "fleet_management_plan": {
                "dispatches": dispatches,
                "recalled": recalled,
                "summary": f"{len(dispatches)} dispatched, {len(recalled)} recalled",
                "timestamp": self._now(),
            }
        }
