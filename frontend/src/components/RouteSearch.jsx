import { useState, useRef, useEffect } from 'react'
import { searchJourney, searchCity } from '../services/api.js'

// ── Constants ─────────────────────────────────────────────────────────────
const MODE_COLORS = { car_fastest: '#3b82f6', car_eco: '#10b981', train: '#8b5cf6', bus: '#f59e0b' }
const MODE_KEY    = { car_fastest: 'car', car_eco: 'eco', train: 'train', bus: 'bus' }

const MODE_AGENTS = {
  car_fastest: [{ name: 'RouteOptimizer', msg: 'Optimal path calculated',   ms: 12 },
                { name: 'TrafficMonitor', msg: 'No incidents detected',      ms: 45 },
                { name: 'FleetManager',   msg: '3 vehicles on route',        ms: 30 }],
  car_eco:     [{ name: 'RouteOptimizer',  msg: 'Green route calculated',    ms: 18 },
                { name: 'EmissionTracker', msg: 'CO₂ reduced by 57%',        ms: 22 },
                { name: 'GreenRoute',      msg: 'Eco alternatives active',   ms: 15 }],
  train:       [{ name: 'ScheduleOptimizer',   msg: 'SNCF schedules synced', ms: 35 },
                { name: 'CapacityPlanner',      msg: 'Seats available',       ms: 28 },
                { name: 'SustainabilityReport', msg: 'Minimal CO₂ confirmed', ms: 41 }],
  bus:         [{ name: 'FleetManager',   msg: 'Departure in 2h30',          ms: 20 },
                { name: 'RouteOptimizer', msg: '3 intermediate stops',       ms: 14 },
                { name: 'FuelOptimizer',  msg: 'Fuel consumption optimized', ms: 19 }],
}

// ── Format helpers ────────────────────────────────────────────────────────
function formatDur(min) {
  if (!min) return '—'
  const h = Math.floor(min / 60), m = Math.round(min % 60)
  return h > 0 ? `${h}h${m.toString().padStart(2, '0')}` : `${m} min`
}
function fmt1(n) { return parseFloat(n || 0).toFixed(1) }
function fmt2(n) { return parseFloat(n || 0).toFixed(2) }

// ── Location Input ────────────────────────────────────────────────────────
function LocationInput({ placeholder, value, onSelect, onEnter }) {
  const [query, setQuery]     = useState('')
  const [sugg, setSugg]       = useState([])
  const [open, setOpen]       = useState(false)
  const timer = useRef(null)

  useEffect(() => { if (value) setQuery(value.name || '') }, [value])

  async function handleChange(e) {
    const q = e.target.value
    setQuery(q)
    // Always notify parent with typed text so Search button enables
    onSelect({ name: q })
    clearTimeout(timer.current)
    if (q.length < 2) { setSugg([]); setOpen(false); return }
    timer.current = setTimeout(async () => {
      try {
        const res = await searchCity(q)
        setSugg(res); setOpen(res.length > 0)
      } catch (_) {}
    }, 300)
  }

  function pick(s) {
    setQuery(s.name)
    setSugg([]); setOpen(false)
    onSelect(s)
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter') { setOpen(false); onEnter?.() }
    if (e.key === 'Escape') { setOpen(false) }
  }

  return (
    <div className="relative flex-1 min-w-0">
      <input
        value={query}
        onChange={handleChange}
        onKeyDown={handleKeyDown}
        onFocus={() => sugg.length && setOpen(true)}
        onBlur={() => setTimeout(() => setOpen(false), 200)}
        placeholder={placeholder}
        className="w-full text-sm px-3 py-2 rounded-lg outline-none"
        style={{ background: 'rgba(255,255,255,0.07)', border: '1px solid rgba(255,255,255,0.12)', color: '#e2e8f0' }}
      />
      {open && (
        <div className="absolute top-full left-0 right-0 z-[9999] mt-1 rounded-lg overflow-hidden shadow-2xl"
          style={{ background: '#13151f', border: '1px solid rgba(255,255,255,0.15)' }}>
          {sugg.map((s, i) => (
            <button key={i} onMouseDown={() => pick(s)}
              className="w-full text-left px-3 py-2.5 hover:bg-white/10 transition-colors border-b border-white/5 last:border-0">
              <div className="text-sm text-slate-100 font-medium">{s.name}</div>
              {s.sub && <div className="text-xs text-slate-500 mt-0.5">{s.sub}</div>}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}

// ── Weather block ─────────────────────────────────────────────────────────
function WeatherBlock({ weather, fromName, toName }) {
  if (!weather) return null
  const { departure: dw, arrival: aw } = weather
  return (
    <div className="rounded-xl p-3" style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)' }}>
      <div className="text-xs font-semibold text-slate-400 tracking-wider mb-2">WEATHER ON ROUTE</div>
      <div className="grid grid-cols-2 gap-3">
        {[{ w: dw, name: fromName, label: 'From' }, { w: aw, name: toName, label: 'To' }].map(({ w, name, label }) => (
          <div key={label}>
            <div className="text-xs text-slate-600 mb-1 truncate">{name || label}</div>
            {w ? (
              <>
                <div className="flex items-center gap-1.5">
                  <span className="text-xl">{w.emoji}</span>
                  <div>
                    <div className="text-sm font-semibold text-white">{w.temp}°C</div>
                    <div className="text-xs text-slate-400">{w.description}</div>
                  </div>
                </div>
                <div className="text-xs text-slate-600 mt-1">Wind: {w.windspeed} km/h</div>
              </>
            ) : <div className="text-xs text-slate-600">Loading…</div>}
          </div>
        ))}
      </div>
    </div>
  )
}

// ── Itinerary card ────────────────────────────────────────────────────────
function ItineraryCard({ route, onView, isSelected }) {
  const color = MODE_COLORS[route.type] || '#3b82f6'
  return (
    <div
      className="rounded-xl p-3 cursor-pointer transition-all"
      style={{
        background: isSelected ? `${color}18` : 'rgba(255,255,255,0.04)',
        border: `1px solid ${isSelected ? color + '55' : 'rgba(255,255,255,0.08)'}`,
      }}
      onClick={() => onView(route)}
    >
      <div className="flex items-start justify-between mb-2 gap-2">
        <div className="flex items-center gap-2">
          <span className="text-xl flex-shrink-0">{route.icon}</span>
          <div>
            <div className="text-sm font-bold text-white">{route.label}</div>
            <div className="text-xs text-slate-500">{route.subtitle}</div>
          </div>
        </div>
        <div className="text-sm font-black flex-shrink-0" style={{ color }}>{formatDur(route.duration_min)}</div>
      </div>

      <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-xs text-slate-400 mb-2">
        <span>📍 {fmt1(route.distance_km)} km</span>
        <span>🌿 {fmt1(route.co2_kg)} kg CO₂</span>
        <span>💶 {fmt2(route.price_eur)} €</span>
        {route.co2_saved_kg
          ? <span className="text-emerald-400">−{fmt1(route.co2_saved_kg)} kg CO₂</span>
          : <span className="text-slate-600">{route.via || ''}</span>}
      </div>

      {/* Departures preview */}
      {route.departures?.slice(0, 2).map((d, i) => (
        <div key={i} className="text-xs text-slate-500">
          🕐 {d.dep_str} → {d.arr_str}
          {d.operator && <span className="ml-1 text-slate-600">({d.operator})</span>}
        </div>
      ))}

      <div className="flex items-center justify-between gap-2 mt-2">
        <div className="flex gap-1 flex-wrap">
          {(route.agents || []).map(a => (
            <span key={a} className="text-xs px-1.5 py-0.5 rounded"
              style={{ background: `${color}22`, color }}>{a}</span>
          ))}
        </div>
        <button
          className="text-xs px-2 py-1 rounded font-semibold flex-shrink-0"
          style={{ background: `${color}33`, color }}
          onClick={e => { e.stopPropagation(); onView(route) }}
        >Show on Map →</button>
      </div>
    </div>
  )
}

// ── Full detail card ──────────────────────────────────────────────────────
function RouteDetailCard({ route, from, to, weather, onBack }) {
  const color  = MODE_COLORS[route.type] || '#3b82f6'
  const agents = MODE_AGENTS[route.type] || MODE_AGENTS.car_fastest

  return (
    <div className="flex-1 flex flex-col min-h-0">
      {/* Back button — always visible at top */}
      <button onClick={onBack}
        className="flex-shrink-0 text-xs py-1.5 px-3 rounded-lg mb-2 font-medium transition-all hover:bg-white/10 text-left"
        style={{ background: 'rgba(255,255,255,0.05)', color: '#64748b', border: '1px solid rgba(255,255,255,0.08)' }}>
        ← Back to Routes
      </button>

      {/* Scrollable content */}
      <div
        className="flex-1 overflow-y-auto min-h-0 flex flex-col gap-2"
        style={{ scrollbarWidth: 'thin', scrollbarColor: 'rgba(255,255,255,0.15) transparent' }}
      >
        {/* Header */}
        <div className="rounded-xl p-3 flex-shrink-0" style={{ background: `${color}12`, border: `1px solid ${color}40` }}>
          <div className="flex items-center gap-2 mb-2">
            <span className="text-xl flex-shrink-0">{route.icon}</span>
            <div className="min-w-0">
              <div className="text-sm font-bold text-white">{route.label}</div>
              <div className="text-xs text-slate-400 truncate">{from.name} → {to.name}</div>
              {from.sub && <div className="text-xs text-slate-600 truncate">{from.sub}</div>}
            </div>
          </div>
          <div className="grid grid-cols-2 gap-1.5">
            {[
              { label: '⏱ Duration',    value: formatDur(route.duration_min) },
              { label: '📍 Distance',   value: `${fmt1(route.distance_km)} km` },
              { label: '🌿 CO₂',        value: `${fmt1(route.co2_kg)} kg`, col: '#10b981' },
              { label: '💶 Est. Price', value: `${fmt2(route.price_eur)} €` },
            ].map((s, i) => (
              <div key={i} className="rounded-lg p-2" style={{ background: 'rgba(0,0,0,0.3)' }}>
                <div className="text-xs text-slate-500">{s.label}</div>
                <div className="text-sm font-bold mt-0.5" style={{ color: s.col || '#e2e8f0' }}>{s.value}</div>
              </div>
            ))}
          </div>
          {route.via && <div className="text-xs text-slate-500 mt-1.5">🛣 Via: {route.via}</div>}
          {route.from_station && (
            <div className="text-xs text-slate-500 mt-1">🚉 {route.from_station} → {route.to_station}</div>
          )}
          {route.co2_saved_kg > 0 && (
            <div className="text-xs text-emerald-400 mt-1">♻️ Saves {fmt1(route.co2_saved_kg)} kg CO₂ vs car</div>
          )}
        </div>

        {/* Train stops */}
        {route.stops?.length > 0 && (
          <div className="rounded-xl p-2.5 flex-shrink-0" style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.07)' }}>
            <div className="text-xs font-semibold text-slate-400 mb-1.5 tracking-wider">STOPS</div>
            <div className="flex flex-wrap gap-1">
              {route.stops.map((s, i) => (
                <span key={i} className="text-xs px-2 py-0.5 rounded-full"
                  style={{ background: `${color}22`, color: color + 'cc' }}>{s}</span>
              ))}
            </div>
          </div>
        )}

        {/* Departures */}
        {route.departures?.length > 0 && (
          <div className="rounded-xl overflow-hidden flex-shrink-0" style={{ border: '1px solid rgba(255,255,255,0.08)' }}>
            <div className="px-3 py-2 text-xs font-semibold text-slate-400 tracking-wider"
              style={{ background: 'rgba(255,255,255,0.04)' }}>NEXT DEPARTURES</div>
            {route.departures.map((d, i) => {
              const dep = d.dep_str || d.depart || '—'
              const arr = d.arr_str || d.arrive || '—'
              const dur = d.dur_min || d.duration_min
              return (
                <div key={i} className="px-3 py-2 flex items-center justify-between border-t border-white/5">
                  <span className="text-sm text-slate-300">🕐 {dep} → {arr}</span>
                  <div className="text-right">
                    <div className="text-xs text-slate-500">{formatDur(dur)}</div>
                    {d.operator && <div className="text-xs text-slate-600">{d.operator}</div>}
                  </div>
                </div>
              )
            })}
          </div>
        )}

        {/* Active agents */}
        <div className="rounded-xl overflow-hidden flex-shrink-0" style={{ border: '1px solid rgba(255,255,255,0.08)' }}>
          <div className="px-3 py-2 text-xs font-semibold text-slate-400 tracking-wider"
            style={{ background: 'rgba(255,255,255,0.04)' }}>ACTIVE AGENTS ON ROUTE</div>
          {agents.map(a => (
            <div key={a.name} className="px-3 py-2 flex items-center gap-2 border-t border-white/5">
              <div className="w-2 h-2 rounded-full bg-emerald-400 flex-shrink-0" style={{ boxShadow: '0 0 4px #10b981' }} />
              <div className="flex-1 min-w-0">
                <div className="text-xs text-slate-200 font-medium">{a.name}</div>
                <div className="text-xs text-slate-600 truncate">{a.msg}</div>
              </div>
              <div className="text-xs text-slate-700 flex-shrink-0">{a.ms}ms</div>
            </div>
          ))}
        </div>

        {/* Weather */}
        <div className="flex-shrink-0">
          <WeatherBlock weather={weather} fromName={from?.name} toName={to?.name} />
        </div>
      </div>
    </div>
  )
}

// ── Main component ────────────────────────────────────────────────────────
export default function RouteSearch({ onRouteSelect, onClear }) {
  const [from, setFrom]         = useState(null)
  const [to, setTo]             = useState(null)
  const [loading, setLoading]   = useState(false)
  const [error, setError]       = useState(null)
  const [result, setResult]     = useState(null)   // full journey API response
  const [selected, setSelected] = useState(null)
  const [showList, setShowList] = useState(false)

  async function search() {
    if (!from?.name || !to?.name) return
    setLoading(true); setError(null); setResult(null); setSelected(null); setShowList(false)
    try {
      const data = await searchJourney(from.name, to.name)
      if (data.error) { setError(data.error); return }
      setResult(data)
      setShowList(true)
      // Show all routes as preview on map
      onRouteSelect({
        from:      data.from,
        to:        data.to,
        itinerary: null,
        allRoutes: data.routes,
        preview:   true,
      })
    } catch (e) {
      setError('Could not reach the backend. Is the server running?')
    } finally {
      setLoading(false)
    }
  }

  function viewOnMap(route) {
    setSelected(route); setShowList(false)
    onRouteSelect({
      from:      result.from,
      to:        result.to,
      itinerary: route,
      allRoutes: result.routes,
      preview:   false,
    })
  }

  function backToList() {
    setShowList(true); setSelected(null)
    onRouteSelect({
      from:      result.from,
      to:        result.to,
      itinerary: null,
      allRoutes: result.routes,
      preview:   true,
    })
  }

  function clearAll() {
    setFrom(null); setTo(null); setResult(null); setSelected(null); setShowList(false); setError(null)
    onClear()
  }

  return (
    <div className="flex flex-col gap-2 w-full h-full">
      {/* Inputs */}
      <div className="flex-shrink-0 flex flex-col gap-2">
        <div className="flex items-center gap-2">
          <span className="text-base flex-shrink-0">📍</span>
          <LocationInput placeholder="From — city, station, airport..." value={from} onSelect={setFrom} onEnter={search} />
        </div>
        <div className="flex items-center gap-2">
          <span className="text-base flex-shrink-0">🎯</span>
          <LocationInput placeholder="To — city, station, airport..." value={to} onSelect={setTo} onEnter={search} />
        </div>
        <div className="flex gap-2">
          <button
            onClick={search}
            disabled={!from?.name || !to?.name || loading}
            className="flex-1 py-2 rounded-lg text-sm font-semibold disabled:opacity-40 transition-all"
            style={{ background: 'rgba(59,130,246,0.25)', color: '#3b82f6', border: '1px solid rgba(59,130,246,0.4)' }}
          >
            {loading ? '⏳ Calculating...' : '🔍 Search Routes'}
          </button>
          {result && (
            <button onClick={clearAll}
              className="px-3 rounded-lg text-sm text-slate-500 hover:text-slate-300 transition-colors"
              style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.08)' }}>
              ✕
            </button>
          )}
        </div>
      </div>

      {error && <div className="text-xs text-red-400 px-1 flex-shrink-0">{error}</div>}

      {/* GTFS source badge */}
      {result && (
        <div className="flex items-center gap-1.5 text-xs flex-shrink-0">
          <div className={`w-1.5 h-1.5 rounded-full ${result.gtfs_source === 'live' ? 'bg-emerald-400' : 'bg-amber-400'}`} />
          <span className="text-slate-600">
            Train data: {result.gtfs_source === 'live' ? 'SNCF GTFS live' : 'estimated'}
          </span>
        </div>
      )}

      {/* Route list */}
      {showList && result && (
        <div className="flex-1 overflow-y-auto min-h-0"
          style={{ scrollbarWidth: 'thin', scrollbarColor: 'rgba(255,255,255,0.15) transparent' }}>
          <div className="text-xs text-slate-500 mb-2 px-1">
            <span className="font-semibold text-white">{result.from?.name}</span>
            <span className="mx-1 text-slate-600">→</span>
            <span className="font-semibold text-white">{result.to?.name}</span>
            <span className="ml-2 text-slate-700">{result.routes?.length} routes</span>
          </div>
          <div className="flex flex-col gap-2 pb-2">
            {(result.routes || []).map(route => (
              <ItineraryCard
                key={route.type}
                route={route}
                onView={viewOnMap}
                isSelected={selected?.type === route.type}
              />
            ))}
          </div>
        </div>
      )}

      {/* Detail view */}
      {selected && !showList && result && (
        <RouteDetailCard
          route={selected}
          from={result.from}
          to={result.to}
          weather={result.weather}
          onBack={backToList}
        />
      )}

      {/* Empty state */}
      {!result && !loading && (
        <div className="flex-1 flex flex-col items-center justify-center text-center gap-3">
          <div className="text-4xl">🗺️</div>
          <div className="text-sm text-slate-500">Enter a departure and<br/>destination to find routes</div>
          <div className="text-xs text-slate-700">Paris → Marseille<br/>Lyon → Bordeaux<br/>Montbéliard → Mulhouse</div>
        </div>
      )}
    </div>
  )
}
