/**
 * IntelliTransport API client
 * All calls go through the Vite proxy → FastAPI backend
 */

const BASE = '/api/v1'

// ── Journey ───────────────────────────────────────────────────────────────

export async function searchJourney(fromCity, toCity, date = null) {
  const body = {
    from_city: fromCity,
    to_city:   toCity,
    date:      date || new Date().toISOString().slice(0, 10),
  }
  const r = await fetch(`${BASE}/journey/search`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body:    JSON.stringify(body),
  })
  if (!r.ok) throw new Error(`Journey search failed: ${r.status}`)
  return r.json()
}

// ── Geocoding ─────────────────────────────────────────────────────────────

export async function searchCity(query) {
  const r = await fetch(`${BASE}/journey/geocode?q=${encodeURIComponent(query)}`)
  if (!r.ok) throw new Error(`Geocode failed: ${r.status}`)
  return r.json()
}

export async function searchStations(query) {
  const r = await fetch(`${BASE}/journey/stations?q=${encodeURIComponent(query)}`)
  if (!r.ok) return []
  return r.json()
}

// ── GTFS status ───────────────────────────────────────────────────────────

export async function getGtfsStatus() {
  const r = await fetch(`${BASE}/journey/gtfs-status`)
  if (!r.ok) return null
  return r.json()
}

// ── Chat ──────────────────────────────────────────────────────────────────

export async function sendChatMessage(message, model = 'mistral') {
  const r = await fetch(`${BASE}/chat`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body:    JSON.stringify({ message, model }),
  })
  if (!r.ok) throw new Error(`Chat failed: ${r.status}`)
  return r.json()
}

// ── System state ──────────────────────────────────────────────────────────

export async function getSystemState() {
  const r = await fetch(`${BASE}/state`)
  if (!r.ok) return null
  return r.json()
}
