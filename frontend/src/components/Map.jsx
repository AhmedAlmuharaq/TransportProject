import { useEffect, useRef } from 'react'

const MARKER_COLORS = {
  incident: '#f43f5e',
  vehicle:  '#06b6d4',
  hub:      '#f59e0b',
  sensor:   '#a78bfa',
}

const MODE_COLORS   = {
  car_fastest: '#3b82f6', car_eco: '#10b981', train: '#8b5cf6', bus: '#f59e0b',
  // legacy keys
  car: '#3b82f6', eco: '#10b981',
}
const MODE_OPACITY  = { car_fastest: 0.25, car_eco: 0.25, train: 0.25, bus: 0.25 }

// ── Known French railway routes ───────────────────────────────────────────
const RAIL_ROUTES = [
  {
    key: ['montbéliard', 'mulhouse'],
    stops: [
      { name: 'Montbéliard',  pos: [47.5073, 6.7990] },
      { name: 'Héricourt',    pos: [47.5500, 6.9000] },
      { name: 'Cernay',       pos: [47.6000, 7.0500] },
      { name: 'Mulhouse',     pos: [47.7486, 7.3398] },
    ],
  },
  {
    key: ['paris', 'lyon'],
    stops: [
      { name: 'Paris Gare de Lyon', pos: [48.8449, 2.3734] },
      { name: 'Dijon-Ville',        pos: [47.3220, 5.0415] },
      { name: 'Mâcon-Loché TGV',    pos: [46.2983, 4.8483] },
      { name: 'Lyon Part-Dieu',     pos: [45.7605, 4.8607] },
    ],
  },
  {
    key: ['paris', 'marseille'],
    stops: [
      { name: 'Paris Gare de Lyon',   pos: [48.8449, 2.3734] },
      { name: 'Valence TGV',          pos: [44.9490, 4.9236] },
      { name: 'Aix-en-Provence TGV',  pos: [43.4545, 5.3185] },
      { name: 'Marseille St-Charles', pos: [43.2965, 5.3811] },
    ],
  },
  {
    key: ['paris', 'bordeaux'],
    stops: [
      { name: 'Paris Montparnasse', pos: [48.8409, 2.3200] },
      { name: 'Poitiers',           pos: [46.5833, 0.3333] },
      { name: 'Angoulême',          pos: [45.6500, 0.1500] },
      { name: 'Bordeaux St-Jean',   pos: [44.8378, -0.5792] },
    ],
  },
  {
    key: ['lyon', 'nice'],
    stops: [
      { name: 'Lyon Part-Dieu', pos: [45.7605, 4.8607] },
      { name: 'Valence',        pos: [44.9333, 4.8917] },
      { name: 'Avignon',        pos: [43.9493, 4.8055] },
      { name: 'Nice Ville',     pos: [43.7102, 7.2620] },
    ],
  },
  {
    key: ['paris', 'nice'],
    stops: [
      { name: 'Paris Gare de Lyon', pos: [48.8449, 2.3734] },
      { name: 'Valence TGV',        pos: [44.9490, 4.9236] },
      { name: 'Marseille',          pos: [43.2965, 5.3811] },
      { name: 'Nice Ville',         pos: [43.7102, 7.2620] },
    ],
  },
  {
    key: ['paris', 'strasbourg'],
    stops: [
      { name: 'Paris Est',          pos: [48.8769, 2.3590] },
      { name: 'Reims',              pos: [49.2583, 4.0317] },
      { name: 'Saverne',            pos: [48.7403, 7.3619] },
      { name: 'Strasbourg',         pos: [48.5848, 7.7354] },
    ],
  },
  {
    key: ['paris', 'rennes'],
    stops: [
      { name: 'Paris Montparnasse', pos: [48.8409, 2.3200] },
      { name: 'Le Mans',            pos: [47.9950, 0.1926] },
      { name: 'Rennes',             pos: [48.1034, -1.6722] },
    ],
  },
  {
    key: ['paris', 'toulouse'],
    stops: [
      { name: 'Paris Montparnasse', pos: [48.8409, 2.3200] },
      { name: 'Bordeaux St-Jean',   pos: [44.8378, -0.5792] },
      { name: 'Toulouse Matabiau',  pos: [43.6110, 1.4530] },
    ],
  },
  {
    key: ['paris', 'nantes'],
    stops: [
      { name: 'Paris Montparnasse', pos: [48.8409, 2.3200] },
      { name: 'Le Mans',            pos: [47.9950, 0.1926] },
      { name: 'Nantes',             pos: [47.2184, -1.5536] },
    ],
  },
]

function findRailRoute(fromCity, toCity) {
  const a = fromCity.toLowerCase()
  const b = toCity.toLowerCase()
  return RAIL_ROUTES.find(r =>
    (r.key[0] && a.includes(r.key[0]) && b.includes(r.key[1])) ||
    (r.key[1] && a.includes(r.key[1]) && b.includes(r.key[0]))
  ) || null
}

// Curved midpoint for unknown rail routes
function curvedRailPath(from, to) {
  const midLat = (from.lat + to.lat) / 2 + (to.lon - from.lon) * 0.15
  const midLon = (from.lon + to.lon) / 2 - (to.lat - from.lat) * 0.15
  // Generate 20 points along a quadratic bezier
  const pts = []
  for (let t = 0; t <= 1; t += 0.05) {
    const t1 = 1 - t
    pts.push([
      t1 * t1 * from.lat + 2 * t1 * t * midLat + t * t * to.lat,
      t1 * t1 * from.lon + 2 * t1 * t * midLon + t * t * to.lon,
    ])
  }
  return pts
}

// ── Map component ─────────────────────────────────────────────────────────
export default function Map({ mapPayload, routeSelection }) {
  const containerRef  = useRef(null)
  const mapRef        = useRef(null)
  const markersRef    = useRef([])
  const routeLinesRef = useRef([])
  const trainAnimRef  = useRef(null)

  // Init map
  useEffect(() => {
    if (mapRef.current || !containerRef.current) return
    import('leaflet').then(L => {
      const map = L.map(containerRef.current, {
        center: [46.8, 2.3], zoom: 6,
        zoomControl: false, attributionControl: false,
      })
      L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',
        { subdomains: 'abcd', maxZoom: 19 }).addTo(map)
      L.control.zoom({ position: 'bottomright' }).addTo(map)
      mapRef.current = { map, L }
    })
    return () => { if (mapRef.current) { mapRef.current.map.remove(); mapRef.current = null } }
  }, [])

  // Agent markers (no route selected)
  useEffect(() => {
    if (!mapRef.current || routeSelection) return
    const { map, L } = mapRef.current
    clearLayers()

    const routes = mapPayload?.routes || []
    routes.forEach(r => {
      const color = r.detour ? '#f59e0b' : '#3b82f6'
      const line = L.polyline(r.path.map(([lat, lon]) => [lat, lon]),
        { color, weight: 3, opacity: 0.65, dashArray: r.detour ? '6 4' : null }
      ).addTo(map)
      line.bindTooltip(`${r.line}${r.detour ? ' (detour)' : ''} — saves ${r.savings} min`, { sticky: true })
      routeLinesRef.current.push(line)
    })

    ;(mapPayload?.markers || []).forEach(m => {
      const color = MARKER_COLORS[m.type] || '#3b82f6'
      const icon = L.divIcon({
        className: '',
        html: `<div style="width:10px;height:10px;border-radius:50%;background:${color};box-shadow:0 0 8px ${color};border:1px solid ${color}88;"></div>`,
        iconSize: [10, 10], iconAnchor: [5, 5],
      })
      const marker = L.marker([m.lat, m.lon], { icon }).addTo(map)
        .bindPopup(`<b>${m.label}</b><br/><span style="color:${color}">${m.type}</span>`)
      markersRef.current.push(marker)
    })

    const ms = mapPayload?.markers || []
    if (ms.length > 0) {
      try { map.fitBounds(ms.map(m => [m.lat, m.lon]), { padding: [40, 40], maxZoom: 12 }) } catch (_) {}
    }
  }, [mapPayload, routeSelection])

  // Route selection (preview all or show one)
  useEffect(() => {
    if (!mapRef.current) return
    const { map, L } = mapRef.current
    clearLayers()
    stopTrainAnim()
    if (!routeSelection) return

    const { from, to, itinerary, allRoutes, preview } = routeSelection

    if (preview && allRoutes) {
      // Draw all 4 routes faded
      allRoutes.forEach(it => {
        drawRouteLayer(map, L, it, from, to, MODE_OPACITY[it.type] || 0.25, 3)
      })
      fitBothPoints(map, L, from, to)
      return
    }

    if (!itinerary) return

    // Draw all faded, selected full opacity
    if (allRoutes) {
      allRoutes.filter(r => r.type !== itinerary.type).forEach(it => {
        drawRouteLayer(map, L, it, from, to, 0.15, 2)
      })
    }

    // Draw selected route prominently
    drawRouteLayer(map, L, itinerary, from, to, 0.9, 5, true)

    // Start/end pins
    addPin(map, L, from, '🟢', '#10b981', `Departure: ${from.name || from.city || ''}`)
    addPin(map, L, to,   '🔴', '#f43f5e', `Arrival: ${to.name || to.city || ''}`)

    fitBothPoints(map, L, from, to)
  }, [routeSelection])

  // ── Helpers ──────────────────────────────────────────────────────────────
  function clearLayers() {
    markersRef.current.forEach(m => m.remove()); markersRef.current = []
    routeLinesRef.current.forEach(l => l.remove()); routeLinesRef.current = []
  }

  function stopTrainAnim() {
    if (trainAnimRef.current) { clearInterval(trainAnimRef.current); trainAnimRef.current = null }
  }

  function addPin(map, L, loc, emoji, color, tooltip) {
    const icon = L.divIcon({
      className: '',
      html: `<div style="background:${color};color:#000;border-radius:50% 50% 50% 0;
        width:28px;height:28px;display:flex;align-items:center;justify-content:center;
        font-size:13px;transform:rotate(-45deg);box-shadow:0 2px 8px ${color}88;
        border:2px solid white;"><span style="transform:rotate(45deg)">${emoji}</span></div>`,
      iconSize: [28, 28], iconAnchor: [14, 28],
    })
    const m = L.marker([loc.lat, loc.lon], { icon }).addTo(map).bindPopup(tooltip)
    markersRef.current.push(m)
  }

  function drawRouteLayer(map, L, it, from, to, opacity, weight, animate = false) {
    const color = MODE_COLORS[it.type] || MODE_COLORS[it.id] || '#3b82f6'

    if (it.type === 'train') {
      drawTrainRoute(map, L, it, from, to, color, opacity, weight, animate)
    } else if (it.geometry) {
      // geometry can be a GeoJSON object {type:"LineString",coordinates:[[lon,lat],...]} or raw array
      const coords = it.geometry?.coordinates || it.geometry
      const latlngs = Array.isArray(coords) ? coords.map(([lon, lat]) => [lat, lon]) : []
      if (latlngs.length > 1) {
        const line = L.polyline(latlngs, { color, weight, opacity }).addTo(map)
        routeLinesRef.current.push(line)
      } else {
        const pts = curvedRailPath(from, to)
        const line = L.polyline(pts, { color, weight, opacity }).addTo(map)
        routeLinesRef.current.push(line)
      }
    } else {
      // Bus or no geometry — curved dashed
      const pts = curvedRailPath(from, to)
      const line = L.polyline(pts, { color, weight, opacity, dashArray: '10 6' }).addTo(map)
      routeLinesRef.current.push(line)
    }
  }

  function drawTrainRoute(map, L, it, from, to, color, opacity, weight, animate) {
    const fromName = from.name || from.city || ''
    const toName   = to.name   || to.city   || ''
    const known = findRailRoute(fromName, toName)
    let stops, latlngs

    if (known) {
      const ordered = fromName.toLowerCase().includes(known.key[0])
        ? known.stops
        : [...known.stops].reverse()
      stops   = ordered
      latlngs = ordered.map(s => s.pos)
    } else {
      latlngs = curvedRailPath(from, to)
      stops   = [{ name: fromName, pos: [from.lat, from.lon] }, { name: toName, pos: [to.lat, to.lon] }]
    }

    const line = L.polyline(latlngs, { color, weight, opacity }).addTo(map)
    routeLinesRef.current.push(line)

    // Station dots
    if (opacity > 0.3) {
      stops.forEach(s => {
        const dot = L.circleMarker(s.pos, {
          radius: 6, color, fillColor: '#1a1d2e',
          fillOpacity: 1, weight: 2, opacity,
        }).addTo(map).bindTooltip(s.name, { permanent: false, direction: 'top' })
        routeLinesRef.current.push(dot)
      })
    }

    // Animated train emoji
    if (animate && latlngs.length >= 2) {
      const trainIcon = L.divIcon({
        className: '',
        html: '<div style="font-size:20px;line-height:1;filter:drop-shadow(0 0 4px #8b5cf6);">🚂</div>',
        iconSize: [24, 24], iconAnchor: [12, 12],
      })
      const trainMarker = L.marker(latlngs[0], { icon: trainIcon, zIndexOffset: 1000 }).addTo(map)
      markersRef.current.push(trainMarker)

      let step = 0
      trainAnimRef.current = setInterval(() => {
        step = (step + 1) % latlngs.length
        trainMarker.setLatLng(latlngs[step])
      }, 150)
    }
  }

  function fitBothPoints(map, L, from, to) {
    try {
      map.fitBounds([[from.lat, from.lon], [to.lat, to.lon]], { padding: [70, 70] })
    } catch (_) {}
  }

  return (
    <div className="relative w-full h-full rounded-xl overflow-hidden">
      <div ref={containerRef} className="w-full h-full" />

      {/* Legend */}
      {!routeSelection && (
        <div className="absolute bottom-3 left-3 glass rounded-lg p-2 z-[1000]">
          <div className="text-xs font-semibold text-slate-500 mb-1">LEGEND</div>
          {Object.entries(MARKER_COLORS).map(([type, color]) => (
            <div key={type} className="flex items-center gap-1.5 text-xs text-slate-400">
              <div className="w-2 h-2 rounded-full flex-shrink-0" style={{ background: color, boxShadow: `0 0 4px ${color}` }} />
              {type}
            </div>
          ))}
          <div className="mt-2 pt-2 border-t border-white/10">
            <div className="text-xs font-semibold text-slate-500 mb-1">ROUTES</div>
            <div className="flex items-center gap-1.5 text-xs text-slate-400">
              <div className="w-4 h-0.5 rounded" style={{ background: '#3b82f6' }} /> normal
            </div>
            <div className="flex items-center gap-1.5 text-xs text-slate-400">
              <div className="w-4 border-t-2 border-dashed" style={{ borderColor: '#f59e0b' }} /> detour
            </div>
          </div>
        </div>
      )}

      {routeSelection && (
        <div className="absolute bottom-3 left-3 glass rounded-lg p-2 z-[1000]">
          <div className="text-xs font-semibold text-slate-500 mb-1">TRANSPORT</div>
          {[['car_fastest','🚗 Car'],['car_eco','🌿 Eco'],['train','🚆 Train'],['bus','🚌 Bus']].map(([type, label]) => (
            <div key={type} className="flex items-center gap-1.5 text-xs text-slate-400">
              <div className="w-4 h-1 rounded" style={{ background: MODE_COLORS[type] }} />
              {label}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
