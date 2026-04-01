export const LAYERS = {
  1: { name: 'Monitoring',   color: '#06b6d4', bg: 'rgba(6,182,212,0.12)',   border: 'rgba(6,182,212,0.35)' },
  2: { name: 'Transport',    color: '#10b981', bg: 'rgba(16,185,129,0.12)',  border: 'rgba(16,185,129,0.35)' },
  3: { name: 'Logistics',    color: '#f59e0b', bg: 'rgba(245,158,11,0.12)',  border: 'rgba(245,158,11,0.35)' },
  4: { name: 'Environment',  color: '#a78bfa', bg: 'rgba(167,139,250,0.12)', border: 'rgba(167,139,250,0.35)' },
}

export const AGENTS = [
  // Layer 1 – Monitoring
  { name: 'TrafficMonitor',   layer: 1, emoji: '🚗', desc: 'Real-time traffic flow & incidents' },
  { name: 'IncidentDetector', layer: 1, emoji: '🚨', desc: 'ML-powered incident classification' },
  { name: 'WeatherMonitor',   layer: 1, emoji: '🌤', desc: 'Meteorological data fusion' },
  { name: 'SensorFusion',     layer: 1, emoji: '📡', desc: 'IoT sensor data aggregation' },
  { name: 'CrowdDensity',     layer: 1, emoji: '👥', desc: 'Hub occupancy & flow' },
  { name: 'AirQuality',       layer: 1, emoji: '💨', desc: 'AQI & pollutant tracking' },
  { name: 'NoiseLevel',       layer: 1, emoji: '🔊', desc: 'Urban noise zone monitoring' },
  // Layer 2 – Transport
  { name: 'RouteOptimizer',       layer: 2, emoji: '🗺️', desc: 'Dynamic route recalculation' },
  { name: 'FleetManager',         layer: 2, emoji: '🚌', desc: 'Vehicle dispatch & recall' },
  { name: 'ScheduleOptimizer',    layer: 2, emoji: '📅', desc: 'Timetable adjustment engine' },
  { name: 'CapacityPlanner',      layer: 2, emoji: '📊', desc: 'Demand-based capacity scaling' },
  { name: 'MaintenancePredictor', layer: 2, emoji: '🔧', desc: 'Predictive vehicle maintenance' },
  { name: 'FuelOptimizer',        layer: 2, emoji: '⛽', desc: 'Fuel efficiency & savings' },
  // Layer 3 – Logistics
  { name: 'FreightCoordinator', layer: 3, emoji: '📦', desc: 'Cross-border freight allocation' },
  { name: 'WarehouseManager',   layer: 3, emoji: '🏭', desc: 'Warehouse inventory & dispatch' },
  { name: 'LastMileDelivery',   layer: 3, emoji: '🛵', desc: 'Last-mile route assignment' },
  { name: 'SupplyChain',        layer: 3, emoji: '🔗', desc: 'Supply chain risk monitoring' },
  { name: 'CustomsClearance',   layer: 3, emoji: '🛃', desc: 'Customs processing tracker' },
  { name: 'ColdChain',          layer: 3, emoji: '❄️', desc: 'Temperature-sensitive shipments' },
  // Layer 4 – Environment
  { name: 'EmissionTracker',      layer: 4, emoji: '🌍', desc: 'CO₂ emission measurement' },
  { name: 'GreenRoute',           layer: 4, emoji: '🌿', desc: 'Eco-friendly route suggestions' },
  { name: 'CarbonFootprint',      layer: 4, emoji: '♻️', desc: 'Fleet carbon footprint reports' },
  { name: 'RenewableEnergy',      layer: 4, emoji: '☀️', desc: 'Solar & wind energy tracking' },
  { name: 'EcoScore',             layer: 4, emoji: '🏅', desc: 'Per-vehicle eco scoring' },
  { name: 'SustainabilityReport', layer: 4, emoji: '📋', desc: 'Compliance & sustainability KPIs' },
]

export function getAgentDetail(name) {
  const agent = AGENTS.find(a => a.name === name)
  const details = {
    TrafficMonitor:   { inputs: ['TomTom API', 'Road sensors'], outputs: ['incidents[]', 'flow_segments[]', 'congestion_level'] },
    IncidentDetector: { inputs: ['traffic_monitor_data', 'ML anomaly model'], outputs: ['active_incidents[]', 'severity_map'] },
    WeatherMonitor:   { inputs: ['Open-Meteo API'], outputs: ['temperature_c', 'wind_speed_kmh', 'condition'] },
    SensorFusion:     { inputs: ['traffic_data', 'weather_data', 'IoT sensors'], outputs: ['fused_readings[]', 'confidence_score'] },
    CrowdDensity:     { inputs: ['Hub sensors', 'ticketing API'], outputs: ['hubs[]', 'avg_density_pct'] },
    AirQuality:       { inputs: ['OpenAQ API'], outputs: ['aqi', 'pm25', 'pm10', 'no2'] },
    NoiseLevel:       { inputs: ['Acoustic sensors'], outputs: ['zones[]', 'avg_db'] },
    RouteOptimizer:   { inputs: ['traffic_monitor_data', 'weather_monitor_data'], outputs: ['routes[]', 'estimated_savings_min'] },
    FleetManager:     { inputs: ['crowd_density_data', 'capacity_plan'], outputs: ['dispatches[]', 'recalled[]'] },
    ScheduleOptimizer:{ inputs: ['incident_detector_data'], outputs: ['updated_schedules[]', 'on_time_gain_pct'] },
    CapacityPlanner:  { inputs: ['crowd_density_data'], outputs: ['high_demand_zones[]', 'recommended_capacity_pct'] },
    MaintenancePredictor: { inputs: ['telematics', 'historical maintenance'], outputs: ['vehicles_at_risk[]', 'next_service_due[]'] },
    FuelOptimizer:    { inputs: ['route_optimization_plan'], outputs: ['savings_liters', 'optimized_routes[]'] },
    FreightCoordinator: { inputs: ['booking system', 'capacity_plan'], outputs: ['loads[]', 'priority_assignments[]'] },
    WarehouseManager: { inputs: ['WMS API'], outputs: ['occupancy_pct', 'pending_orders', 'urgent_dispatches'] },
    LastMileDelivery: { inputs: ['route_optimization_plan', 'delivery orders'], outputs: ['assignments[]', 'eta_minutes'] },
    SupplyChain:      { inputs: ['partner APIs', 'port data'], outputs: ['disruptions[]', 'risk_level'] },
    CustomsClearance: { inputs: ['customs API'], outputs: ['pending_items[]', 'avg_clearance_hours'] },
    ColdChain:        { inputs: ['weather_monitor_data', 'reefer telemetry'], outputs: ['monitored_shipments[]', 'temp_alerts[]'] },
    EmissionTracker:  { inputs: ['fleet_management_plan', 'fuel_optimization_plan'], outputs: ['co2_kg_total', 'co2_saved_kg', 'hotspots[]'] },
    GreenRoute:       { inputs: ['route_optimization_plan', 'emission_tracking_data'], outputs: ['alternatives[]', 'emission_reduction_pct'] },
    CarbonFootprint:  { inputs: ['emission_tracking_data'], outputs: ['daily_kg', 'weekly_kg', 'baseline_kg'] },
    RenewableEnergy:  { inputs: ['weather_monitor_data', 'depot sensors'], outputs: ['solar_kwh', 'wind_kwh', 'grid_dependency_pct'] },
    EcoScore:         { inputs: ['fuel_optimization_plan', 'emission_tracking_data'], outputs: ['fleet_scores[]', 'avg_score'] },
    SustainabilityReport: { inputs: ['all Layer 4 outputs'], outputs: ['actions_taken[]', 'projected_savings_kg', 'compliance_pct'] },
  }
  return { ...agent, ...(details[name] || {}) }
}

export function buildMockState() {
  const statuses = ['running', 'done', 'idle', 'error']
  const weights  = [0.3, 0.45, 0.2, 0.05]
  const pick = () => statuses[weights.reduce((acc, w, i) => (Math.random() < w && acc === -1 ? i : acc), -1) === -1 ? 1 : weights.reduce((acc, w, i) => (Math.random() < w && acc === -1 ? i : acc), -1)]

  const agent_statuses = AGENTS.map(a => ({
    agent: a.name,
    layer: a.layer,
    status: ['running','done','idle','done','done'][Math.floor(Math.random()*5)],
    timestamp: new Date().toISOString(),
  }))

  const metrics = {
    active_incidents:     Math.floor(Math.random() * 12),
    routes_optimized:     Math.floor(Math.random() * 20),
    co2_saved_kg_today:   Math.round(Math.random() * 550 + 50),
    eco_score_avg:        Math.round((Math.random() * 40 + 55) * 10) / 10,
    deliveries_completed: Math.floor(Math.random() * 180 + 20),
    freight_loads_active: Math.floor(Math.random() * 45 + 5),
    renewable_energy_pct: Math.round((Math.random() * 60 + 20) * 10) / 10,
    fleet_size:           Math.floor(Math.random() * 70 + 80),
    on_time_pct:          Math.round((Math.random() * 23 + 75) * 10) / 10,
  }

  const map_markers = Array.from({ length: 18 }, (_, i) => ({
    id: `M-${i}`,
    lat: 48.75 + Math.random() * 0.3,
    lon: 2.20 + Math.random() * 0.4,
    type: ['incident','vehicle','hub','sensor'][Math.floor(Math.random()*4)],
    label: `Asset ${i}`,
  }))

  return { agent_statuses, metrics, map_payload: { markers: map_markers }, event_log: [] }
}
