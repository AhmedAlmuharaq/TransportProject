from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class TrafficMonitorAgent(BaseAgent):
    name = "TrafficMonitor"
    layer = 1

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        # Real implementation: call TomTom Traffic Flow API
        # GET https://api.tomtom.com/traffic/services/4/flowSegmentData/absolute/10/json
        incidents = [
            {"id": f"INC-{i:03d}", "type": t, "lat": 48.8 + random.uniform(-0.1, 0.1),
             "lon": 2.3 + random.uniform(-0.1, 0.1), "severity": random.choice(["low", "medium", "high"])}
            for i, t in enumerate(["accident", "roadwork", "congestion", "closure"])
        ]
        flow_segments = [
            {"segment_id": f"SEG-{i}", "speed_kmh": random.randint(10, 90),
             "free_flow_speed": 90, "current_travel_time": random.randint(2, 15)}
            for i in range(8)
        ]
        levels = ["light", "moderate", "heavy", "severe"]
        return {
            "traffic_monitor_data": {
                "incidents": incidents,
                "flow_segments": flow_segments,
                "congestion_level": random.choice(levels),
                "timestamp": self._now(),
            }
        }
