from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class GreenRouteAgent(BaseAgent):
    name = "GreenRoute"
    layer = 4

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        route_plan = state.get("route_optimization_plan") or {}
        routes = route_plan.get("routes", [])

        alternatives = [
            {
                "original_route": r["route_id"],
                "green_route_id": f"GR-{r['route_id']}",
                "emission_reduction_pct": round(random.uniform(10, 35), 1),
                "extra_time_min": random.randint(2, 10),
                "uses_electric": random.choice([True, False]),
            }
            for r in routes[:4]
        ]
        avg_reduction = round(
            sum(a["emission_reduction_pct"] for a in alternatives) / max(1, len(alternatives)), 1
        )

        return {
            "green_route_recommendation": {
                "alternatives": alternatives,
                "emission_reduction_pct": avg_reduction,
                "timestamp": self._now(),
            }
        }
