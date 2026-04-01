from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class WeatherMonitorAgent(BaseAgent):
    name = "WeatherMonitor"
    layer = 1

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        # Real implementation: GET https://api.open-meteo.com/v1/forecast
        # ?latitude=48.85&longitude=2.35&current=temperature_2m,wind_speed_10m,precipitation
        conditions = ["Clear", "Cloudy", "Rain", "Fog", "Snow", "Thunderstorm"]
        temp = round(random.uniform(-5, 35), 1)
        condition = random.choice(conditions)

        return {
            "weather_monitor_data": {
                "temperature_c": temp,
                "wind_speed_kmh": round(random.uniform(0, 80), 1),
                "precipitation_mm": round(random.uniform(0, 20), 2),
                "condition": condition,
                "timestamp": self._now(),
            }
        }
