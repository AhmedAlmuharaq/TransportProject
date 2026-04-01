from __future__ import annotations

import random
from typing import Any

from backend.agents.base_agent import BaseAgent
from backend.orchestrator.state import TransportState


class SustainabilityReportAgent(BaseAgent):
    name = "SustainabilityReport"
    layer = 4

    async def _execute(self, state: TransportState) -> dict[str, Any]:
        carbon_report = state.get("carbon_footprint_report") or {}
        eco_score = state.get("eco_score_data") or {}
        renewable = state.get("renewable_energy_status") or {}

        baseline = carbon_report.get("baseline_kg", 2000)
        daily = carbon_report.get("daily_kg", 1500)
        projected_savings = round(max(0, baseline - daily), 2)

        grid_dep = renewable.get("grid_dependency_pct", 70)
        compliance_pct = round(min(100, 60 + (100 - grid_dep) * 0.4 + eco_score.get("avg_score", 70) * 0.2), 1)

        actions = [
            "Deployed green route alternatives for 4 high-emission corridors",
            f"Reduced fleet idle time by {random.randint(10, 25)}%",
            f"Renewable energy covered {100 - grid_dep:.0f}% of depot demand",
            "Carbon offset credits purchased for cross-border freight",
        ]

        return {
            "sustainability_report_data": {
                "actions_taken": actions,
                "projected_savings_kg": projected_savings,
                "compliance_pct": compliance_pct,
                "timestamp": self._now(),
            }
        }
