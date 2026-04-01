from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class CarbonFootprintAgent(BaseAgent):
    name = "CarbonFootprint"
    layer = 4

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        emission_data = state.get("emission_tracking_data") or {}
        daily_total = emission_data.get("co2_kg_total", random.uniform(800, 2000))

        return {
            "carbon_footprint_report": {
                "daily_kg": round(daily_total, 2),
                "weekly_kg": round(daily_total * 7 * random.uniform(0.9, 1.1), 2),
                "baseline_kg": round(daily_total * 1.3, 2),
                "timestamp": self._now(),
            }
        }
