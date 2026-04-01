from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class RouteOptimizerAgent(BaseAgent):
    name = "RouteOptimizer"
    layer = 2

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        traffic = state.get("traffic_monitor_data") or {}
        weather = state.get("weather_monitor_data") or {}

        congestion = traffic.get("congestion_level", "moderate")
        condition = weather.get("condition", "Clear")

        penalty = {"severe": 25, "heavy": 15, "moderate": 8, "light": 3}.get(congestion, 8)
        weather_penalty = 10 if condition in ("Rain", "Snow", "Fog", "Thunderstorm") else 0

        routes = [
            {
                "route_id": f"R-{i:03d}",
                "line": f"Line {chr(65+i)}",
                "original_time_min": 45 + i * 5,
                "optimized_time_min": max(10, 45 + i * 5 - penalty - random.randint(0, 5)),
                "detour": random.choice([True, False]),
            }
            for i in range(6)
        ]

        return {
            "route_optimization_plan": {
                "routes": routes,
                "estimated_savings_min": penalty + weather_penalty,
                "affected_lines": [r["line"] for r in routes if r["detour"]],
                "timestamp": self._now(),
            }
        }
