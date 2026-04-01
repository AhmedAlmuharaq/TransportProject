from __future__ import annotations

from typing import Annotated, Any, TypedDict
import operator


def _append(existing: list, new: list) -> list:
    """Reducer: append new items to existing list (safe for concurrent writes)."""
    return (existing or []) + (new or [])


# ---------------------------------------------------------------------------
# Layer 1 – Monitoring data shapes
# ---------------------------------------------------------------------------

class TrafficMonitorData(TypedDict, total=False):
    incidents: list[dict]
    flow_segments: list[dict]
    congestion_level: str
    timestamp: str


class IncidentDetectorData(TypedDict, total=False):
    active_incidents: list[dict]
    severity_map: dict[str, int]
    timestamp: str


class WeatherMonitorData(TypedDict, total=False):
    temperature_c: float
    wind_speed_kmh: float
    precipitation_mm: float
    condition: str
    timestamp: str


class SensorFusionData(TypedDict, total=False):
    fused_readings: list[dict]
    confidence_score: float
    timestamp: str


class CrowdDensityData(TypedDict, total=False):
    hubs: list[dict]   # [{hub_id, name, density_pct, lat, lon}]
    avg_density_pct: float
    timestamp: str


class AirQualityData(TypedDict, total=False):
    aqi: int
    pm25: float
    pm10: float
    no2: float
    timestamp: str


class NoiseLevelData(TypedDict, total=False):
    zones: list[dict]  # [{zone_id, db_level, lat, lon}]
    avg_db: float
    timestamp: str


# ---------------------------------------------------------------------------
# Layer 2 – Transport plan shapes
# ---------------------------------------------------------------------------

class RouteOptimizationPlan(TypedDict, total=False):
    routes: list[dict]
    estimated_savings_min: int
    affected_lines: list[str]
    timestamp: str


class FleetManagementPlan(TypedDict, total=False):
    dispatches: list[dict]
    recalled: list[str]
    summary: str
    timestamp: str


class ScheduleOptimizationPlan(TypedDict, total=False):
    updated_schedules: list[dict]
    on_time_gain_pct: float
    timestamp: str


class CapacityPlan(TypedDict, total=False):
    high_demand_zones: list[dict]
    recommended_capacity_pct: float
    timestamp: str


class MaintenancePrediction(TypedDict, total=False):
    vehicles_at_risk: list[dict]
    next_service_due: list[dict]
    timestamp: str


class FuelOptimizationPlan(TypedDict, total=False):
    savings_liters: float
    optimized_routes: list[str]
    timestamp: str


# ---------------------------------------------------------------------------
# Layer 3 – Logistics output shapes
# ---------------------------------------------------------------------------

class FreightCoordinationPlan(TypedDict, total=False):
    loads: list[dict]
    priority_assignments: list[dict]
    timestamp: str


class WarehouseStatus(TypedDict, total=False):
    occupancy_pct: float
    pending_orders: int
    urgent_dispatches: int
    timestamp: str


class LastMileDeliveryPlan(TypedDict, total=False):
    assignments: list[dict]
    eta_minutes: int
    timestamp: str


class SupplyChainStatus(TypedDict, total=False):
    disruptions: list[dict]
    risk_level: str
    timestamp: str


class CustomsClearanceStatus(TypedDict, total=False):
    pending_items: list[dict]
    avg_clearance_hours: float
    timestamp: str


class ColdChainStatus(TypedDict, total=False):
    monitored_shipments: list[dict]
    temp_alerts: list[dict]
    timestamp: str


# ---------------------------------------------------------------------------
# Layer 4 – Environment output shapes
# ---------------------------------------------------------------------------

class EmissionTrackingData(TypedDict, total=False):
    co2_kg_total: float
    co2_saved_kg: float
    hotspots: list[dict]
    timestamp: str


class GreenRouteRecommendation(TypedDict, total=False):
    alternatives: list[dict]
    emission_reduction_pct: float
    timestamp: str


class CarbonFootprintReport(TypedDict, total=False):
    daily_kg: float
    weekly_kg: float
    baseline_kg: float
    timestamp: str


class RenewableEnergyStatus(TypedDict, total=False):
    solar_kwh: float
    wind_kwh: float
    grid_dependency_pct: float
    timestamp: str


class EcoScoreData(TypedDict, total=False):
    fleet_scores: list[dict]  # [{vehicle_id, score}]
    avg_score: float
    timestamp: str


class SustainabilityReport(TypedDict, total=False):
    actions_taken: list[str]
    projected_savings_kg: float
    compliance_pct: float
    timestamp: str


# ---------------------------------------------------------------------------
# Master graph state
# ---------------------------------------------------------------------------

class TransportState(TypedDict, total=False):
    # --- cycle metadata ---
    cycle_id: int
    cycle_ts: str
    next_layer: int
    error: str | None

    # --- Layer 1 outputs ---
    traffic_monitor_data: TrafficMonitorData
    incident_detector_data: IncidentDetectorData
    weather_monitor_data: WeatherMonitorData
    sensor_fusion_data: SensorFusionData
    crowd_density_data: CrowdDensityData
    air_quality_data: AirQualityData
    noise_level_data: NoiseLevelData

    # --- Layer 2 outputs ---
    route_optimization_plan: RouteOptimizationPlan
    fleet_management_plan: FleetManagementPlan
    schedule_optimization_plan: ScheduleOptimizationPlan
    capacity_plan: CapacityPlan
    maintenance_prediction: MaintenancePrediction
    fuel_optimization_plan: FuelOptimizationPlan

    # --- Layer 3 outputs ---
    freight_coordination_plan: FreightCoordinationPlan
    warehouse_status: WarehouseStatus
    last_mile_delivery_plan: LastMileDeliveryPlan
    supply_chain_status: SupplyChainStatus
    customs_clearance_status: CustomsClearanceStatus
    cold_chain_status: ColdChainStatus

    # --- Layer 4 outputs ---
    emission_tracking_data: EmissionTrackingData
    green_route_recommendation: GreenRouteRecommendation
    carbon_footprint_report: CarbonFootprintReport
    renewable_energy_status: RenewableEnergyStatus
    eco_score_data: EcoScoreData
    sustainability_report_data: SustainabilityReport

    # --- cross-cutting (append reducers for concurrency safety) ---
    agent_statuses: Annotated[list[dict], _append]
    event_log: Annotated[list[dict], _append]

    # --- frontend payloads ---
    map_payload: dict[str, Any]
    metrics: dict[str, Any]
    chat_response: str | None
