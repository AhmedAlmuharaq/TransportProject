from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class EcoScoreAgent(BaseAgent):
    name = "EcoScore"
    layer = 4

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        fuel_plan = state.get("fuel_optimization_plan") or {}
        emission_data = state.get("emission_tracking_data") or {}

        savings = fuel_plan.get("savings_liters", 0)
        co2_saved = emission_data.get("co2_saved_kg", 0)

        base_score = 50 + min(30, savings / 10) + min(20, co2_saved / 50)
        fleet_scores = [
            {
                "vehicle_id": f"VEH-{100+i}",
                "score": round(min(100, base_score + random.uniform(-15, 15)), 1),
                "grade": random.choice(["A", "A", "B", "B", "C"]),
            }
            for i in range(10)
        ]
        avg_score = round(sum(v["score"] for v in fleet_scores) / len(fleet_scores), 1)

        return {
            "eco_score_data": {
                "fleet_scores": fleet_scores,
                "avg_score": avg_score,
                "timestamp": self._now(),
            }
        }
