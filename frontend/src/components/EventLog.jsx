import { useEffect, useRef, useState } from 'react'
import { LAYERS } from '../mockData.js'

const LEVEL_COLOR = {
  info:  '#06b6d4',
  warn:  '#f59e0b',
  error: '#f43f5e',
}

function formatTime(iso) {
  try {
    return new Date(iso).toLocaleTimeString('en-GB', { hour12: false })
  } catch {
    return '--:--:--'
  }
}

export default function EventLog({ eventLog }) {
  const [events, setEvents] = useState([])
  const tickerRef = useRef(null)

  useEffect(() => {
    if (!eventLog?.length) return
    setEvents(prev => {
      const combined = [...eventLog, ...prev]
      return combined.slice(0, 40)
    })
  }, [eventLog])

  if (!events.length) {
    return (
      <div className="h-full flex items-center px-4 text-xs text-slate-600 italic">
        Waiting for agent events…
      </div>
    )
  }

  const displayEvents = events.slice(0, 15)

  return (
    <div className="h-full flex items-center overflow-hidden px-2">
      <div className="text-xs font-bold text-slate-600 tracking-widest mr-3 flex-shrink-0">
        EVENTS
      </div>
      <div className="overflow-hidden flex-1">
        <div ref={tickerRef} className="ticker-inner flex gap-8 whitespace-nowrap">
          {displayEvents.map((ev, i) => {
            const layer = LAYERS[ev.layer]
            const levelColor = LEVEL_COLOR[ev.level] || LEVEL_COLOR.info
            return (
              <span key={i} className="inline-flex items-center gap-2 text-xs">
                <span className="text-slate-600">{formatTime(ev.ts)}</span>
                <span
                  className="px-1.5 py-0.5 rounded text-xs font-bold"
                  style={{ color: layer?.color || '#94a3b8', background: layer?.bg || 'rgba(148,163,184,0.1)' }}
                >
                  L{ev.layer}
                </span>
                <span style={{ color: levelColor }} className="font-medium">{ev.agent}</span>
                <span className="text-slate-500">{ev.message}</span>
              </span>
            )
          })}
          {/* duplicate for seamless loop */}
          {displayEvents.map((ev, i) => {
            const layer = LAYERS[ev.layer]
            const levelColor = LEVEL_COLOR[ev.level] || LEVEL_COLOR.info
            return (
              <span key={`dup-${i}`} className="inline-flex items-center gap-2 text-xs">
                <span className="text-slate-600">{formatTime(ev.ts)}</span>
                <span
                  className="px-1.5 py-0.5 rounded text-xs font-bold"
                  style={{ color: layer?.color || '#94a3b8', background: layer?.bg || 'rgba(148,163,184,0.1)' }}
                >
                  L{ev.layer}
                </span>
                <span style={{ color: levelColor }} className="font-medium">{ev.agent}</span>
                <span className="text-slate-500">{ev.message}</span>
              </span>
            )
          })}
        </div>
      </div>
    </div>
  )
}
