from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState

ZONES = [
    {"zone_id": "Z-001", "name": "City Center",   "lat": 48.860, "lon": 2.347},
    {"zone_id": "Z-002", "name": "Airport Ring",  "lat": 49.005, "lon": 2.550},
    {"zone_id": "Z-003", "name": "Motorway A1",   "lat": 48.950, "lon": 2.400},
    {"zone_id": "Z-004", "name": "Residential",   "lat": 48.840, "lon": 2.310},
    {"zone_id": "Z-005", "name": "Industrial Est", "lat": 48.870, "lon": 2.410},
]


class NoiseLevelAgent(BaseAgent):
    name = "NoiseLevel"
    layer = 1

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        zones_with_noise = [
            {**z, "db_level": round(random.uniform(45, 95), 1)}
            for z in ZONES
        ]
        avg_db = round(sum(z["db_level"] for z in zones_with_noise) / len(zones_with_noise), 1)

        return {
            "noise_level_data": {
                "zones": zones_with_noise,
                "avg_db": avg_db,
                "timestamp": self._now(),
            }
        }
