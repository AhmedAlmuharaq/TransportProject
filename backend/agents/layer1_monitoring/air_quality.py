from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class AirQualityAgent(BaseAgent):
    name = "AirQuality"
    layer = 1

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        # Real implementation: OpenAQ API v3
        # GET https://api.openaq.org/v3/locations?coordinates=48.85,2.35&radius=10000
        pm25 = round(random.uniform(5, 80), 2)
        pm10 = round(random.uniform(10, 120), 2)
        no2 = round(random.uniform(10, 200), 2)
        # Simplified AQI calculation (US EPA breakpoints approximation)
        aqi = int(min(500, (pm25 / 80) * 150 + (no2 / 200) * 100))

        return {
            "air_quality_data": {
                "aqi": aqi,
                "pm25": pm25,
                "pm10": pm10,
                "no2": no2,
                "timestamp": self._now(),
            }
        }
