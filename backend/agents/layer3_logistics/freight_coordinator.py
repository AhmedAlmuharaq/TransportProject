from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class FreightCoordinatorAgent(BaseAgent):
    name = "FreightCoordinator"
    layer = 3

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        loads = [
            {
                "load_id": f"FRT-{i:04d}",
                "origin": random.choice(["Paris", "Lyon", "Marseille", "Bordeaux"]),
                "destination": random.choice(["Frankfurt", "Brussels", "Amsterdam", "London"]),
                "weight_kg": random.randint(500, 20000),
                "deadline_hours": random.randint(6, 72),
                "status": random.choice(["pending", "in_transit", "delayed"]),
            }
            for i in range(8)
        ]
        priority_assignments = [
            {"load_id": l["load_id"], "vehicle": f"TRUCK-{100+i}", "priority": "high"}
            for i, l in enumerate(loads[:3])
        ]

        return {
            "freight_coordination_plan": {
                "loads": loads,
                "priority_assignments": priority_assignments,
                "timestamp": self._now(),
            }
        }
