from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class RenewableEnergyAgent(BaseAgent):
    name = "RenewableEnergy"
    layer = 4

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        weather = state.get("weather_monitor_data") or {}
        condition = weather.get("condition", "Clear")
        wind_speed = weather.get("wind_speed_kmh", 20)

        solar_factor = 1.0 if condition == "Clear" else (0.4 if condition == "Cloudy" else 0.1)
        wind_factor = min(1.0, wind_speed / 50)

        solar_kwh = round(random.uniform(100, 500) * solar_factor, 2)
        wind_kwh = round(random.uniform(50, 300) * wind_factor, 2)
        total_demand = random.uniform(500, 1200)
        grid_dep = max(0, round((total_demand - solar_kwh - wind_kwh) / total_demand * 100, 1))

        return {
            "renewable_energy_status": {
                "solar_kwh": solar_kwh,
                "wind_kwh": wind_kwh,
                "grid_dependency_pct": grid_dep,
                "timestamp": self._now(),
            }
        }
