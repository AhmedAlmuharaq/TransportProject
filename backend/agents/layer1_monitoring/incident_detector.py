from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class IncidentDetectorAgent(BaseAgent):
    name = "IncidentDetector"
    layer = 1

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        traffic = state.get("traffic_monitor_data") or {}
        raw_incidents = traffic.get("incidents", [])

        severity_map: dict[str, int] = {"low": 0, "medium": 0, "high": 0}
        active_incidents = []
        for inc in raw_incidents:
            sev = inc.get("severity", "low")
            severity_map[sev] = severity_map.get(sev, 0) + 1
            active_incidents.append({
                **inc,
                "detected_at": self._now(),
                "response_required": sev == "high",
            })

        # Simulate additional ML-detected anomalies
        if random.random() > 0.6:
            active_incidents.append({
                "id": "INC-ML-001",
                "type": "anomaly",
                "severity": "medium",
                "lat": 48.85 + random.uniform(-0.05, 0.05),
                "lon": 2.35 + random.uniform(-0.05, 0.05),
                "detected_at": self._now(),
                "response_required": False,
            })
            severity_map["medium"] += 1

        return {
            "incident_detector_data": {
                "active_incidents": active_incidents,
                "severity_map": severity_map,
                "timestamp": self._now(),
            }
        }
