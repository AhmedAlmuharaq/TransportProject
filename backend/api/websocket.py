from __future__ import annotations

import asyncio
import json
import logging
import random
from datetime import datetime, timezone
from typing import Any

from fastapi import WebSocket, WebSocketDisconnect

from backend.config import settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Shared broadcast state (updated by the orchestrator cycle)
# ---------------------------------------------------------------------------
_broadcast_state: dict[str, Any] = {}


def update_broadcast_state(new_state: dict[str, Any]) -> None:
    _broadcast_state.clear()
    _broadcast_state.update(new_state)


# ---------------------------------------------------------------------------
# Connection manager
# ---------------------------------------------------------------------------

class ConnectionManager:
    def __init__(self) -> None:
        self._active: list[WebSocket] = []

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self._active.append(ws)
        logger.info("WS client connected (total=%d)", len(self._active))

    def disconnect(self, ws: WebSocket) -> None:
        self._active.remove(ws)
        logger.info("WS client disconnected (total=%d)", len(self._active))

    async def broadcast(self, data: dict[str, Any]) -> None:
        payload = json.dumps(data)
        dead: list[WebSocket] = []
        for ws in self._active:
            try:
                await ws.send_text(payload)
            except Exception:  # noqa: BLE001
                dead.append(ws)
        for ws in dead:
            self._active.remove(ws)


manager = ConnectionManager()


# ---------------------------------------------------------------------------
# Mock state builder (used until the real graph runs)
# ---------------------------------------------------------------------------

AGENTS = [
    # Layer 1 – Monitoring
    {"name": "TrafficMonitor",   "layer": 1},
    {"name": "IncidentDetector", "layer": 1},
    {"name": "WeatherMonitor",   "layer": 1},
    {"name": "SensorFusion",     "layer": 1},
    {"name": "CrowdDensity",     "layer": 1},
    {"name": "AirQuality",       "layer": 1},
    {"name": "NoiseLevel",       "layer": 1},
    # Layer 2 – Transport
    {"name": "RouteOptimizer",       "layer": 2},
    {"name": "FleetManager",         "layer": 2},
    {"name": "ScheduleOptimizer",    "layer": 2},
    {"name": "CapacityPlanner",      "layer": 2},
    {"name": "MaintenancePredictor", "layer": 2},
    {"name": "FuelOptimizer",        "layer": 2},
    # Layer 3 – Logistics
    {"name": "FreightCoordinator", "layer": 3},
    {"name": "WarehouseManager",   "layer": 3},
    {"name": "LastMileDelivery",   "layer": 3},
    {"name": "SupplyChain",        "layer": 3},
    {"name": "CustomsClearance",   "layer": 3},
    {"name": "ColdChain",          "layer": 3},
    # Layer 4 – Environment
    {"name": "EmissionTracker",      "layer": 4},
    {"name": "GreenRoute",           "layer": 4},
    {"name": "CarbonFootprint",      "layer": 4},
    {"name": "RenewableEnergy",      "layer": 4},
    {"name": "EcoScore",             "layer": 4},
    {"name": "SustainabilityReport", "layer": 4},
]


def _build_mock_state() -> dict[str, Any]:
    statuses = ["running", "done", "idle", "error"]
    weights  = [0.3, 0.45, 0.2, 0.05]
    agent_statuses = [
        {
            "agent":     a["name"],
            "layer":     a["layer"],
            "status":    random.choices(statuses, weights)[0],
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        for a in AGENTS
    ]

    events = [
        {
            "ts":      datetime.now(timezone.utc).isoformat(),
            "agent":   a["name"],
            "layer":   a["layer"],
            "message": f"{a['name']} cycle complete",
            "level":   "info",
        }
        for a in random.sample(AGENTS, 5)
    ]

    map_markers = [
        {"id": f"M-{i}", "lat": 48.75 + random.uniform(0, 0.3),
         "lon": 2.20 + random.uniform(0, 0.4),
         "type": random.choice(["incident", "vehicle", "hub", "sensor"]),
         "label": f"Asset {i}"}
        for i in range(15)
    ]

    return {
        "cycle_id":       random.randint(1, 9999),
        "cycle_ts":       datetime.now(timezone.utc).isoformat(),
        "agent_statuses": agent_statuses,
        "event_log":      events,
        "map_payload":    {"markers": map_markers, "heatmap": []},
        "metrics": {
            "active_incidents":     random.randint(0, 12),
            "routes_optimized":     random.randint(0, 20),
            "co2_saved_kg_today":   round(random.uniform(50, 600), 1),
            "eco_score_avg":        round(random.uniform(55, 95), 1),
            "deliveries_completed": random.randint(20, 200),
            "freight_loads_active": random.randint(5, 50),
            "renewable_energy_pct": round(random.uniform(20, 80), 1),
            "fleet_size":           random.randint(80, 150),
            "on_time_pct":          round(random.uniform(75, 98), 1),
        },
    }


# ---------------------------------------------------------------------------
# Broadcast loop
# ---------------------------------------------------------------------------

async def broadcast_loop() -> None:
    logger.info("WebSocket broadcast loop started (interval=%.1fs)",
                settings.ws_broadcast_interval_seconds)
    while True:
        await asyncio.sleep(settings.ws_broadcast_interval_seconds)
        state = dict(_broadcast_state) if _broadcast_state else _build_mock_state()
        try:
            await manager.broadcast(state)
        except Exception as exc:  # noqa: BLE001
            logger.error("Broadcast error: %s", exc)


# ---------------------------------------------------------------------------
# WebSocket endpoint
# ---------------------------------------------------------------------------

async def ws_endpoint(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    # Send initial snapshot immediately
    initial = _broadcast_state if _broadcast_state else _build_mock_state()
    await websocket.send_text(json.dumps(initial))
    try:
        while True:
            await websocket.receive_text()   # keep-alive / ping-pong
    except WebSocketDisconnect:
        manager.disconnect(websocket)
