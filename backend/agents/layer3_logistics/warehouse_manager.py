from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class WarehouseManagerAgent(BaseAgent):
    name = "WarehouseManager"
    layer = 3

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        return {
            "warehouse_status": {
                "occupancy_pct": round(random.uniform(40, 95), 1),
                "pending_orders": random.randint(20, 200),
                "urgent_dispatches": random.randint(0, 15),
                "timestamp": self._now(),
            }
        }
