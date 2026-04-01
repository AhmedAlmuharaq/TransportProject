from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class SensorFusionAgent(BaseAgent):
    name = "SensorFusion"
    layer = 1

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        traffic = state.get("traffic_monitor_data") or {}
        weather = state.get("weather_monitor_data") or {}
        air = state.get("air_quality_data") or {}

        sources = []
        if traffic:
            sources.append({"source": "traffic", "weight": 0.4,
                            "congestion": traffic.get("congestion_level", "unknown")})
        if weather:
            sources.append({"source": "weather", "weight": 0.3,
                            "condition": weather.get("condition", "unknown")})
        if air:
            sources.append({"source": "air_quality", "weight": 0.3,
                            "aqi": air.get("aqi", 0)})

        # Synthetic IoT sensor readings
        for i in range(5):
            sources.append({
                "source": f"iot_sensor_{i}",
                "weight": 0.1,
                "value": round(random.uniform(0, 100), 2),
            })

        confidence = round(random.uniform(0.75, 0.99), 3)

        return {
            "sensor_fusion_data": {
                "fused_readings": sources,
                "confidence_score": confidence,
                "timestamp": self._now(),
            }
        }
