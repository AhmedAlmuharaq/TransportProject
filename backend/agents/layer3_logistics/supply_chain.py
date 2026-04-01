from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class SupplyChainAgent(BaseAgent):
    name = "SupplyChain"
    layer = 3

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        disruption_types = ["port_delay", "supplier_shortage", "customs_hold", "weather_block"]
        disruptions = [
            {
                "id": f"DIS-{i:03d}",
                "type": random.choice(disruption_types),
                "severity": random.choice(["low", "medium", "high"]),
                "affected_routes": random.randint(1, 5),
                "estimated_delay_hours": random.randint(2, 48),
            }
            for i in range(random.randint(0, 4))
        ]
        risk_level = "high" if any(d["severity"] == "high" for d in disruptions) else (
            "medium" if disruptions else "low"
        )

        return {
            "supply_chain_status": {
                "disruptions": disruptions,
                "risk_level": risk_level,
                "timestamp": self._now(),
            }
        }
