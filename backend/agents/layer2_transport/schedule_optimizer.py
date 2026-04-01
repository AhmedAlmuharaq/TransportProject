from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class ScheduleOptimizerAgent(BaseAgent):
    name = "ScheduleOptimizer"
    layer = 2

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        incident_data = state.get("incident_detector_data") or {}
        high_severity = incident_data.get("severity_map", {}).get("high", 0)

        delay_buffer = 5 + high_severity * 3
        schedules = [
            {
                "line": f"Line {chr(65+i)}",
                "original_departure": f"{8+i}:00",
                "adjusted_departure": f"{8+i}:{delay_buffer:02d}",
                "reason": "traffic incident" if high_severity > 0 else "optimization",
            }
            for i in range(5)
        ]

        return {
            "schedule_optimization_plan": {
                "updated_schedules": schedules,
                "on_time_gain_pct": round(random.uniform(5, 20), 1),
                "timestamp": self._now(),
            }
        }
