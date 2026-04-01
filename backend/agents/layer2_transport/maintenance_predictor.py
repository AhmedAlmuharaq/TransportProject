from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class MaintenancePredictorAgent(BaseAgent):
    name = "MaintenancePredictor"
    layer = 2

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        vehicle_pool = [f"VEH-{100+i}" for i in range(20)]
        at_risk = random.sample(vehicle_pool, random.randint(1, 4))

        vehicles_at_risk = [
            {
                "vehicle_id": v,
                "risk_score": round(random.uniform(0.6, 0.95), 2),
                "predicted_failure": random.choice(["engine", "brakes", "transmission", "tires"]),
                "days_until_failure": random.randint(1, 14),
            }
            for v in at_risk
        ]
        next_service_due = [
            {"vehicle_id": f"VEH-{200+i}", "service_type": "routine", "due_in_days": random.randint(1, 30)}
            for i in range(3)
        ]

        return {
            "maintenance_prediction": {
                "vehicles_at_risk": vehicles_at_risk,
                "next_service_due": next_service_due,
                "timestamp": self._now(),
            }
        }
