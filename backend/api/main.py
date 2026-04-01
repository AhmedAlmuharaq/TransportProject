from __future__ import annotations

import asyncio
import logging

import uvicorn
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.api.routes import router
from backend.api.journey import router as journey_router
from backend.api.websocket import broadcast_loop, ws_endpoint

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("transportproject")

app = FastAPI(
    title="TransportProject API",
    description="Multi-Agent AI Transportation System — 25 agents across 4 layers",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(journey_router)


@app.get("/")
async def root():
    return {
        "system": "IntelliTransport",
        "status": "running",
        "agents": 25,
        "layers": 4,
        "websocket": "ws://localhost:8000/ws/updates",
    }


@app.websocket("/ws/updates")
async def websocket_updates(websocket: WebSocket) -> None:
    await ws_endpoint(websocket)


@app.on_event("startup")
async def on_startup() -> None:
    logger.info("TransportProject backend starting up...")
    asyncio.create_task(broadcast_loop())
    asyncio.create_task(_orchestrator_loop())
    asyncio.create_task(_load_gtfs_background())
    logger.info("Backend ready at http://%s:%d", settings.api_host, settings.api_port)


async def _load_gtfs_background() -> None:
    """Load SNCF GTFS data in background — doesn't block startup."""
    from backend.services import sncf_service
    logger.info("Starting SNCF GTFS download in background…")
    success = await sncf_service.load_gtfs()
    if success:
        logger.info(
            "SNCF GTFS ready: %d stops, %d trips",
            len(sncf_service._stops), len(sncf_service._trips),
        )
    else:
        logger.warning("SNCF GTFS unavailable — using estimated train data")


def _build_derived(state: dict) -> dict:
    """Build metrics and map_payload from real agent outputs."""
    traffic   = state.get("traffic_monitor_data") or {}
    route     = state.get("route_optimization_plan") or {}
    emission  = state.get("emission_tracking_data") or {}
    eco       = state.get("eco_score_data") or {}
    lastmile  = state.get("last_mile_delivery_plan") or {}
    freight   = state.get("freight_coordination_plan") or {}
    renewable = state.get("renewable_energy_status") or {}
    fleet     = state.get("fleet_management_plan") or {}
    schedule  = state.get("schedule_optimization_plan") or {}
    crowd     = state.get("crowd_density_data") or {}
    noise     = state.get("noise_level_data") or {}

    solar     = renewable.get("solar_kwh", 0) or 0
    wind      = renewable.get("wind_kwh", 0) or 0
    grid_dep  = renewable.get("grid_dependency_pct", 70) or 70
    renewable_pct = round(100 - grid_dep, 1)

    metrics = {
        "active_incidents":     len(traffic.get("incidents", [])),
        "routes_optimized":     len(route.get("routes", [])),
        "co2_saved_kg_today":   emission.get("co2_saved_kg", 0),
        "eco_score_avg":        eco.get("avg_score", 0),
        "deliveries_completed": len(lastmile.get("assignments", [])),
        "freight_loads_active": len(freight.get("loads", [])),
        "renewable_energy_pct": renewable_pct,
        "fleet_size":           len(fleet.get("dispatches", [])),
        "on_time_pct":          schedule.get("on_time_gain_pct", 0),
        "congestion_level":     traffic.get("congestion_level", "—"),
        "co2_total_kg":         emission.get("co2_kg_total", 0),
    }

    markers = []
    for inc in traffic.get("incidents", []):
        markers.append({"id": inc["id"], "lat": inc["lat"], "lon": inc["lon"],
                        "type": "incident", "label": inc.get("type", "incident")})
    for hub in crowd.get("hubs", []):
        markers.append({"id": f"hub-{hub.get('hub_id','')}", "lat": hub["lat"], "lon": hub["lon"],
                        "type": "hub", "label": hub.get("name", "hub")})
    for zone in noise.get("zones", []):
        markers.append({"id": f"sensor-{zone.get('zone_id','')}", "lat": zone["lat"], "lon": zone["lon"],
                        "type": "sensor", "label": f"{zone.get('db_level',0)} dB"})

    # Fixed Paris transport network waypoints [lat, lon]
    _ROUTE_PATHS = [
        # Line A: CDG → Gare du Nord → Châtelet → Gare de Lyon
        [[49.009, 2.547], [48.880, 2.355], [48.859, 2.347], [48.845, 2.373]],
        # Line B: La Défense → Châtelet → Gare de Lyon → Vincennes area
        [[48.892, 2.240], [48.859, 2.347], [48.845, 2.373], [48.848, 2.440]],
        # Line C: Versailles → Boulogne → Châtelet → Vincennes
        [[48.803, 2.120], [48.835, 2.240], [48.859, 2.347], [48.848, 2.440]],
        # Line D: Gare du Nord → République → Nation → Orly area
        [[48.880, 2.355], [48.868, 2.363], [48.848, 2.395], [48.745, 2.390]],
        # Line E: La Défense → Gare du Nord → Pantin → CDG
        [[48.892, 2.240], [48.880, 2.355], [48.895, 2.410], [49.009, 2.547]],
        # Line F: Massy → Orly → Nation → Gare de Lyon
        [[48.730, 2.256], [48.745, 2.390], [48.848, 2.395], [48.845, 2.373]],
    ]

    affected = set(route.get("affected_lines", []))
    route_lines = []
    for i, r in enumerate(route.get("routes", [])):
        if i >= len(_ROUTE_PATHS):
            break
        route_lines.append({
            "id":      r["route_id"],
            "line":    r["line"],
            "path":    _ROUTE_PATHS[i],
            "detour":  r.get("detour", False),
            "savings": r.get("original_time_min", 0) - r.get("optimized_time_min", 0),
        })

    return {"metrics": metrics, "map_payload": {"markers": markers, "routes": route_lines, "heatmap": []}}


async def _orchestrator_loop() -> None:
    """Run the LangGraph graph in a background cycle every 10 seconds."""
    from backend.orchestrator.graph import transport_graph
    from backend.api.websocket import update_broadcast_state
    from datetime import datetime, timezone

    cycle = 0
    while True:
        cycle += 1
        try:
            initial_state = {
                "cycle_id": cycle,
                "cycle_ts": datetime.now(timezone.utc).isoformat(),
                "agent_statuses": [],
                "event_log": [],
            }
            result = await transport_graph.ainvoke(initial_state)
            full = {**dict(result), **_build_derived(dict(result))}
            update_broadcast_state(full)
            logger.debug("Orchestrator cycle %d complete", cycle)
        except Exception as exc:  # noqa: BLE001
            logger.error("Orchestrator error (cycle %d): %s", cycle, exc)
        await asyncio.sleep(10)


if __name__ == "__main__":
    uvicorn.run(
        "backend.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=False,
    )
