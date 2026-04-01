from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class FuelOptimizerAgent(BaseAgent):
    name = "FuelOptimizer"
    layer = 2

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        route_plan = state.get("route_optimization_plan") or {}
        routes = route_plan.get("routes", [])

        optimized_routes = [r["route_id"] for r in routes if r.get("detour")]
        savings_liters = round(len(optimized_routes) * random.uniform(15, 40), 2)

        return {
            "fuel_optimization_plan": {
                "savings_liters": savings_liters,
                "optimized_routes": optimized_routes,
                "timestamp": self._now(),
            }
        }
