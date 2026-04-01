from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState

HUBS = [
    {"hub_id": "HUB-CDG",  "name": "Charles de Gaulle Airport", "lat": 49.009,  "lon": 2.547},
    {"hub_id": "HUB-GDN",  "name": "Gare du Nord",              "lat": 48.880,  "lon": 2.355},
    {"hub_id": "HUB-GDL",  "name": "Gare de Lyon",              "lat": 48.845,  "lon": 2.373},
    {"hub_id": "HUB-DEF",  "name": "La Défense",                "lat": 48.892,  "lon": 2.240},
    {"hub_id": "HUB-CHT",  "name": "Châtelet–Les Halles",       "lat": 48.859,  "lon": 2.347},
]


class CrowdDensityAgent(BaseAgent):
    name = "CrowdDensity"
    layer = 1

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        hubs_with_density = [
            {**hub, "density_pct": round(random.uniform(10, 100), 1)}
            for hub in HUBS
        ]
        avg = round(sum(h["density_pct"] for h in hubs_with_density) / len(hubs_with_density), 1)

        return {
            "crowd_density_data": {
                "hubs": hubs_with_density,
                "avg_density_pct": avg,
                "timestamp": self._now(),
            }
        }
