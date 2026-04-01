from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class LastMileDeliveryAgent(BaseAgent):
    name = "LastMileDelivery"
    layer = 3

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        route_plan = state.get("route_optimization_plan") or {}
        routes = route_plan.get("routes", [])

        assignments = [
            {
                "delivery_id": f"DEL-{i:04d}",
                "courier": random.choice(["bike", "scooter", "van", "drone"]),
                "packages": random.randint(1, 10),
                "zone": random.choice(["North", "South", "East", "West", "Center"]),
                "optimized_route": routes[i % len(routes)]["route_id"] if routes else f"R-{i:03d}",
            }
            for i in range(12)
        ]

        return {
            "last_mile_delivery_plan": {
                "assignments": assignments,
                "eta_minutes": random.randint(15, 90),
                "timestamp": self._now(),
            }
        }
