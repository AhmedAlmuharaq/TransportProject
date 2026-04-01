from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class ColdChainAgent(BaseAgent):
    name = "ColdChain"
    layer = 3

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        weather = state.get("weather_monitor_data") or {}
        ambient_temp = weather.get("temperature_c", 20.0)

        shipments = [
            {
                "shipment_id": f"CC-{i:04d}",
                "product_type": random.choice(["vaccines", "fresh_produce", "frozen_food", "chemicals"]),
                "required_temp_c": random.choice([-20, -18, 2, 4, 8]),
                "current_temp_c": round(random.uniform(-22, 15), 1),
                "ambient_temp_c": ambient_temp,
                "vehicle_id": f"REEFER-{i:02d}",
            }
            for i in range(6)
        ]
        temp_alerts = [
            s for s in shipments
            if abs(s["current_temp_c"] - s["required_temp_c"]) > 3
        ]

        return {
            "cold_chain_status": {
                "monitored_shipments": shipments,
                "temp_alerts": temp_alerts,
                "timestamp": self._now(),
            }
        }
