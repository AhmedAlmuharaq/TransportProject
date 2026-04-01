import { useState } from 'react'
import { useWebSocket } from './hooks/useWebSocket.js'
import AgentPanel from './components/AgentPanel.jsx'
import Map from './components/Map.jsx'
import MetricsPanel from './components/MetricsPanel.jsx'
import ChatPanel from './components/ChatPanel.jsx'
import EventLog from './components/EventLog.jsx'
import RouteSearch from './components/RouteSearch.jsx'

const TABS = ['MAP', 'CHAT']

export default function App() {
  const { state, connected } = useWebSocket()
  const [tab, setTab] = useState('MAP')
  const [routeSelection, setRouteSelection] = useState(null)

  const { agent_statuses, metrics, map_payload, event_log } = state || {}

  const runningCount = (agent_statuses || []).filter(a => a.status === 'running').length
  const doneCount    = (agent_statuses || []).filter(a => a.status === 'done').length

  return (
    <div className="flex flex-col h-screen bg-bg overflow-hidden">

      {/* ── Top bar ─────────────────────────────────────────────── */}
      <header
        className="flex-shrink-0 flex items-center gap-4 px-4 py-2"
        style={{ borderBottom: '1px solid #2a2d3e', background: 'rgba(15,17,23,0.9)' }}
      >
        {/* Brand */}
        <div className="flex items-center gap-2 flex-shrink-0">
          <div
            className="w-7 h-7 rounded-lg flex items-center justify-center font-black text-sm"
            style={{ background: 'linear-gradient(135deg, #3b82f6, #06b6d4)' }}
          >
            T
          </div>
          <div>
            <div className="text-sm font-black text-white tracking-tight leading-none">
              TRANSPORT<span className="text-accent">PROJECT</span>
            </div>
            <div className="text-xs text-slate-600 leading-none">Multi-Agent AI System</div>
          </div>
        </div>

        {/* Status pills */}
        <div className="flex items-center gap-2 flex-shrink-0">
          <div className="flex items-center gap-1.5 px-2 py-1 rounded-full text-xs"
            style={{ background: 'rgba(6,182,212,0.1)', border: '1px solid rgba(6,182,212,0.25)' }}>
            <div className={`w-1.5 h-1.5 rounded-full ${connected ? 'bg-cyan-400 status-running' : 'bg-slate-600'}`} />
            <span className={connected ? 'text-cyan-400' : 'text-slate-600'}>
              {connected ? 'LIVE' : 'MOCK'}
            </span>
          </div>
          <div className="flex items-center gap-1.5 px-2 py-1 rounded-full text-xs"
            style={{ background: 'rgba(16,185,129,0.1)', border: '1px solid rgba(16,185,129,0.25)' }}>
            <span className="text-emerald-400">{doneCount} done</span>
          </div>
          <div className="flex items-center gap-1.5 px-2 py-1 rounded-full text-xs"
            style={{ background: 'rgba(6,182,212,0.1)', border: '1px solid rgba(6,182,212,0.25)' }}>
            <span className="text-cyan-300">{runningCount} running</span>
          </div>
        </div>

        <div className="flex-1" />

        {/* Layer legend */}
        <div className="hidden lg:flex items-center gap-3 text-xs text-slate-600 flex-shrink-0">
          {[
            { n: 'Monitoring',  c: '#06b6d4' },
            { n: 'Transport',   c: '#10b981' },
            { n: 'Logistics',   c: '#f59e0b' },
            { n: 'Environment', c: '#a78bfa' },
          ].map(l => (
            <div key={l.n} className="flex items-center gap-1">
              <div className="w-1.5 h-1.5 rounded-full" style={{ background: l.c }} />
              <span>{l.n}</span>
            </div>
          ))}
        </div>

        <div className="text-xs text-slate-700 flex-shrink-0">
          {new Date().toLocaleTimeString('en-GB', { hour12: false })}
        </div>
      </header>

      {/* ── Main content ────────────────────────────────────────── */}
      <div className="flex flex-1 gap-2 p-2 min-h-0">

        {/* Left: Agent panel */}
        <div
          className="glass rounded-xl p-3 flex-shrink-0 flex flex-col"
          style={{ width: '280px', minWidth: '260px' }}
        >
          <AgentPanel agentStatuses={agent_statuses} />
        </div>

        {/* Center: Map / Chat tabs */}
        <div className="flex-1 flex flex-col gap-2 min-w-0">
          {/* Tab switcher */}
          <div className="flex gap-1 flex-shrink-0">
            {TABS.map(t => (
              <button
                key={t}
                onClick={() => setTab(t)}
                className="px-4 py-1.5 rounded-lg text-xs font-bold transition-all"
                style={{
                  background: tab === t ? 'rgba(59,130,246,0.2)' : 'rgba(255,255,255,0.04)',
                  color: tab === t ? '#3b82f6' : '#475569',
                  border: `1px solid ${tab === t ? 'rgba(59,130,246,0.4)' : 'transparent'}`,
                }}
              >
                {t}
              </button>
            ))}
          </div>

          {/* Tab content */}
          <div className="flex-1 glass rounded-xl overflow-hidden p-2 min-h-0">
            {tab === 'MAP' ? (
              <Map mapPayload={map_payload} routeSelection={routeSelection} />
            ) : (
              <ChatPanel />
            )}
          </div>
        </div>

        {/* Right: Metrics or Route Search */}
        <div
          className="glass rounded-xl p-3 flex-shrink-0 flex flex-col min-h-0"
          style={{ width: '380px', minWidth: '340px' }}
        >
          {tab === 'MAP' ? (
            <RouteSearch
              onRouteSelect={setRouteSelection}
              onClear={() => setRouteSelection(null)}
            />
          ) : (
            <MetricsPanel metrics={metrics} />
          )}
        </div>

      </div>

      {/* ── Bottom event ticker ──────────────────────────────────── */}
      <footer
        className="flex-shrink-0 h-8 overflow-hidden"
        style={{ borderTop: '1px solid #2a2d3e', background: 'rgba(15,17,23,0.95)' }}
      >
        <EventLog eventLog={event_log} />
      </footer>

    </div>
  )
}
