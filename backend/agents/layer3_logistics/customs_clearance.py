from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class CustomsClearanceAgent(BaseAgent):
    name = "CustomsClearance"
    layer = 3

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        pending_items = [
            {
                "item_id": f"CST-{i:04d}",
                "type": random.choice(["electronics", "pharmaceuticals", "automotive", "food", "machinery"]),
                "origin_country": random.choice(["CN", "US", "DE", "JP", "KR"]),
                "status": random.choice(["pending", "under_review", "approved", "held"]),
                "submitted_hours_ago": random.randint(1, 72),
            }
            for i in range(random.randint(3, 10))
        ]

        return {
            "customs_clearance_status": {
                "pending_items": pending_items,
                "avg_clearance_hours": round(random.uniform(2, 24), 1),
                "timestamp": self._now(),
            }
        }
