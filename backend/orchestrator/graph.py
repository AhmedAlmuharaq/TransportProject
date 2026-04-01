from __future__ import annotations

from langgraph.graph import StateGraph, END

from backend.orchestrator.state import TransportState
from backend.agents.layer1_monitoring import (
    TrafficMonitorAgent, IncidentDetectorAgent, WeatherMonitorAgent,
    SensorFusionAgent, CrowdDensityAgent, AirQualityAgent, NoiseLevelAgent,
)
from backend.agents.layer2_transport import (
    RouteOptimizerAgent, FleetManagerAgent, ScheduleOptimizerAgent,
    CapacityPlannerAgent, MaintenancePredictorAgent, FuelOptimizerAgent,
)
from backend.agents.layer3_logistics import (
    FreightCoordinatorAgent, WarehouseManagerAgent, LastMileDeliveryAgent,
    SupplyChainAgent, CustomsClearanceAgent, ColdChainAgent,
)
from backend.agents.layer4_environment import (
    EmissionTrackerAgent, GreenRouteAgent, CarbonFootprintAgent,
    RenewableEnergyAgent, EcoScoreAgent, SustainabilityReportAgent,
)

# ---------------------------------------------------------------------------
# Agent singletons
# ---------------------------------------------------------------------------
_traffic        = TrafficMonitorAgent()
_incident       = IncidentDetectorAgent()
_weather        = WeatherMonitorAgent()
_sensor         = SensorFusionAgent()
_crowd          = CrowdDensityAgent()
_air            = AirQualityAgent()
_noise          = NoiseLevelAgent()

_route          = RouteOptimizerAgent()
_fleet          = FleetManagerAgent()
_schedule       = ScheduleOptimizerAgent()
_capacity       = CapacityPlannerAgent()
_maintenance    = MaintenancePredictorAgent()
_fuel           = FuelOptimizerAgent()

_freight        = FreightCoordinatorAgent()
_warehouse      = WarehouseManagerAgent()
_lastmile       = LastMileDeliveryAgent()
_supplychain    = SupplyChainAgent()
_customs        = CustomsClearanceAgent()
_coldchain      = ColdChainAgent()

_emission       = EmissionTrackerAgent()
_greenroute     = GreenRouteAgent()
_carbon         = CarbonFootprintAgent()
_renewable      = RenewableEnergyAgent()
_ecoscore       = EcoScoreAgent()
_sustainability = SustainabilityReportAgent()


# ---------------------------------------------------------------------------
# Barrier pass-through nodes (collect layer outputs before proceeding)
# ---------------------------------------------------------------------------

async def _layer1_barrier(state: TransportState) -> dict:
    return {"next_layer": 2}

async def _layer2_barrier(state: TransportState) -> dict:
    return {"next_layer": 3}

async def _layer3_barrier(state: TransportState) -> dict:
    return {"next_layer": 4}

async def _layer4_barrier(state: TransportState) -> dict:
    return {"next_layer": 0}


# ---------------------------------------------------------------------------
# Build the LangGraph
# ---------------------------------------------------------------------------

def build_graph() -> StateGraph:
    builder = StateGraph(TransportState)

    # --- Layer 1 nodes ---
    builder.add_node("traffic_monitor",   _traffic.run)
    builder.add_node("incident_detector", _incident.run)
    builder.add_node("weather_monitor",   _weather.run)
    builder.add_node("sensor_fusion",     _sensor.run)
    builder.add_node("crowd_density",     _crowd.run)
    builder.add_node("air_quality",       _air.run)
    builder.add_node("noise_level",       _noise.run)
    builder.add_node("layer1_barrier",    _layer1_barrier)

    # --- Layer 2 nodes ---
    builder.add_node("route_optimizer",       _route.run)
    builder.add_node("fleet_manager",         _fleet.run)
    builder.add_node("schedule_optimizer",    _schedule.run)
    builder.add_node("capacity_planner",      _capacity.run)
    builder.add_node("maintenance_predictor", _maintenance.run)
    builder.add_node("fuel_optimizer",        _fuel.run)
    builder.add_node("layer2_barrier",        _layer2_barrier)

    # --- Layer 3 nodes ---
    builder.add_node("freight_coordinator", _freight.run)
    builder.add_node("warehouse_manager",   _warehouse.run)
    builder.add_node("last_mile_delivery",  _lastmile.run)
    builder.add_node("supply_chain",        _supplychain.run)
    builder.add_node("customs_clearance",   _customs.run)
    builder.add_node("cold_chain",          _coldchain.run)
    builder.add_node("layer3_barrier",      _layer3_barrier)

    # --- Layer 4 nodes ---
    builder.add_node("emission_tracker",      _emission.run)
    builder.add_node("green_route",           _greenroute.run)
    builder.add_node("carbon_footprint",      _carbon.run)
    builder.add_node("renewable_energy",      _renewable.run)
    builder.add_node("eco_score",             _ecoscore.run)
    builder.add_node("sustainability_report", _sustainability.run)
    builder.add_node("layer4_barrier",        _layer4_barrier)

    # --- Edges: entry → Layer 1 fan-out ---
    builder.set_entry_point("traffic_monitor")
    for node in ("incident_detector", "weather_monitor", "air_quality", "crowd_density", "noise_level"):
        builder.add_edge("traffic_monitor", node)

    # Layer 1 → barrier
    for node in ("traffic_monitor", "incident_detector", "weather_monitor",
                 "air_quality", "crowd_density", "noise_level"):
        builder.add_edge(node, "sensor_fusion")
    builder.add_edge("sensor_fusion", "layer1_barrier")

    # Layer 1 barrier → Layer 2 fan-out
    for node in ("route_optimizer", "fleet_manager", "schedule_optimizer",
                 "capacity_planner", "maintenance_predictor"):
        builder.add_edge("layer1_barrier", node)

    # Layer 2 nodes → fuel_optimizer (depends on route plan) → barrier
    for node in ("route_optimizer", "fleet_manager", "schedule_optimizer",
                 "capacity_planner", "maintenance_predictor"):
        builder.add_edge(node, "fuel_optimizer")
    builder.add_edge("fuel_optimizer", "layer2_barrier")

    # Layer 2 barrier → Layer 3 fan-out
    for node in ("freight_coordinator", "warehouse_manager", "last_mile_delivery",
                 "supply_chain", "customs_clearance", "cold_chain"):
        builder.add_edge("layer2_barrier", node)

    # Layer 3 → barrier
    for node in ("freight_coordinator", "warehouse_manager", "last_mile_delivery",
                 "supply_chain", "customs_clearance", "cold_chain"):
        builder.add_edge(node, "layer3_barrier")

    # Layer 3 barrier → Layer 4 fan-out
    for node in ("emission_tracker", "green_route", "carbon_footprint",
                 "renewable_energy", "eco_score"):
        builder.add_edge("layer3_barrier", node)

    # Layer 4 → sustainability_report (aggregator) → barrier
    for node in ("emission_tracker", "green_route", "carbon_footprint",
                 "renewable_energy", "eco_score"):
        builder.add_edge(node, "sustainability_report")
    builder.add_edge("sustainability_report", "layer4_barrier")
    builder.add_edge("layer4_barrier", END)

    return builder.compile()


transport_graph = build_graph()
