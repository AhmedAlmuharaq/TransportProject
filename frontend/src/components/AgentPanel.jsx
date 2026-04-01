import { useState, useRef, useEffect } from 'react'
import { AGENTS, LAYERS, getAgentDetail } from '../mockData.js'

const STATUS_CONFIG = {
  running: { color: '#06b6d4', dot: 'bg-cyan-400 status-running', label: 'ACTIVE',  icon: '🟢' },
  done:    { color: '#10b981', dot: 'bg-emerald-400',             label: 'DONE',    icon: '✅' },
  idle:    { color: '#64748b', dot: 'bg-slate-500',               label: 'IDLE',    icon: '⚪' },
  error:   { color: '#f43f5e', dot: 'bg-rose-500',                label: 'ERROR',   icon: '🔴' },
}

const MOCK_MESSAGES = {
  running: ['Processing data...', 'Analyzing inputs...', 'Computing results...'],
  done:    ['Cycle complete', 'Data updated', 'Results ready'],
  idle:    ['Waiting for input', 'Standby mode', 'Ready'],
  error:   ['Retry scheduled', 'Check logs', 'Error recovered'],
}

function mockLatency() { return Math.floor(Math.random() * 80 + 5) }

function SparkBar({ values, color }) {
  const max = Math.max(...values, 1)
  return (
    <div className="flex items-end gap-0.5 h-6">
      {values.map((v, i) => (
        <div
          key={i}
          className="flex-1 rounded-sm transition-all"
          style={{
            height: `${Math.max(15, (v / max) * 100)}%`,
            background: i === values.length - 1 ? color : `${color}55`,
          }}
        />
      ))}
    </div>
  )
}

function AgentDetailInline({ agent, status }) {
  const detail  = getAgentDetail(agent.name)
  const layer   = LAYERS[agent.layer]
  const sc      = STATUS_CONFIG[status] || STATUS_CONFIG.idle
  const msgs    = MOCK_MESSAGES[status] || MOCK_MESSAGES.idle
  const message = msgs[Math.floor(Date.now() / 5000) % msgs.length]
  const latency = useRef(mockLatency())
  const sparkValues = useRef(Array.from({ length: 8 }, () => Math.floor(Math.random() * 60 + 10)))

  return (
    <div
      className="rounded-xl overflow-hidden"
      style={{ background: layer.bg, border: `1px solid ${layer.border}` }}
    >
      {/* Header */}
      <div className="px-3 pt-3 pb-2 flex items-center gap-2">
        <span className="text-2xl">{agent.emoji}</span>
        <div className="flex-1 min-w-0">
          <div className="text-sm font-bold text-white">{agent.name}</div>
          <div className="text-xs text-slate-400">Layer {agent.layer} — {layer.name}</div>
        </div>
        <div className="text-right flex-shrink-0">
          <div className="text-xs font-bold" style={{ color: sc.color }}>{sc.icon} {sc.label}</div>
          <div className="text-xs text-slate-500">{latency.current}ms</div>
        </div>
      </div>

      <div className="mx-3 border-t" style={{ borderColor: layer.border }} />

      {/* Status message */}
      <div className="px-3 py-2">
        <div className="text-xs text-slate-300">{message}</div>
        <div className="text-xs text-slate-500 mt-0.5">{agent.desc}</div>
      </div>

      <div className="mx-3 border-t" style={{ borderColor: layer.border }} />

      {/* Inputs / Outputs */}
      <div className="grid grid-cols-2 gap-2 px-3 py-2">
        <div>
          <div className="text-xs font-bold text-slate-500 mb-1">INPUTS</div>
          {(detail.inputs || []).map(inp => (
            <div key={inp} className="text-xs text-cyan-300 leading-5">→ {inp}</div>
          ))}
        </div>
        <div>
          <div className="text-xs font-bold text-slate-500 mb-1">OUTPUTS</div>
          {(detail.outputs || []).map(out => (
            <div key={out} className="text-xs text-emerald-300 leading-5">← {out}</div>
          ))}
        </div>
      </div>

      <div className="mx-3 border-t" style={{ borderColor: layer.border }} />

      {/* Response time chart */}
      <div className="px-3 py-2">
        <div className="text-xs text-slate-500 mb-1">RESPONSE TIME (ms)</div>
        <SparkBar values={sparkValues.current} color={layer.color} />
      </div>

      {/* Last run */}
      <div className="px-3 pb-3">
        <div className="text-xs text-slate-600">
          Last run: {new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
        </div>
      </div>
    </div>
  )
}

function AgentRow({ agent, status, expanded, onClick }) {
  const layer = LAYERS[agent.layer]
  const sc    = STATUS_CONFIG[status] || STATUS_CONFIG.idle
  const ref   = useRef(null)

  return (
    <div>
      <button
        onClick={onClick}
        className="w-full text-left px-2 py-2 rounded-lg transition-all duration-150 hover:bg-white/5"
        style={{
          border:     expanded ? `1px solid ${layer.color}66` : '1px solid transparent',
          background: expanded ? layer.bg : 'transparent',
        }}
      >
        <div className="flex items-center gap-2">
          <span className="text-base">{agent.emoji}</span>
          <span className="flex-1 text-xs font-medium text-slate-200">{agent.name}</span>
          <span className={`w-2 h-2 rounded-full flex-shrink-0 ${sc.dot}`} />
          <span className="text-slate-600 text-xs">{expanded ? '▲' : '▼'}</span>
        </div>
      </button>

      {/* Inline expand — CSS max-height transition */}
      <div
        ref={ref}
        className="overflow-hidden transition-all duration-300 ease-in-out"
        style={{ maxHeight: expanded ? '500px' : '0px', opacity: expanded ? 1 : 0 }}
      >
        <div className="mt-1 mb-2">
          <AgentDetailInline agent={agent} status={status} />
        </div>
      </div>
    </div>
  )
}

export default function AgentPanel({ agentStatuses }) {
  const [expanded, setExpanded] = useState(null)
  const [filter, setFilter]     = useState(0)

  const statusMap = {}
  ;(agentStatuses || []).forEach(s => { statusMap[s.agent] = s.status })

  const visible = filter === 0 ? AGENTS : AGENTS.filter(a => a.layer === filter)

  return (
    <div className="flex flex-col h-full gap-2">
      {/* Header */}
      <div className="flex items-center justify-between px-1 flex-shrink-0">
        <span className="text-xs font-bold text-slate-400 tracking-widest">AGENTS</span>
        <span className="text-xs text-slate-600">{AGENTS.length} total</span>
      </div>

      {/* Layer filter */}
      <div className="flex gap-1 flex-shrink-0">
        {[0, 1, 2, 3, 4].map(l => (
          <button
            key={l}
            onClick={() => setFilter(l)}
            className="flex-1 text-xs py-1 rounded transition-all"
            style={{
              background: filter === l ? (l === 0 ? '#3b82f6' : LAYERS[l]?.color) : 'rgba(255,255,255,0.05)',
              color: filter === l ? '#fff' : '#64748b',
            }}
          >
            {l === 0 ? 'ALL' : `L${l}`}
          </button>
        ))}
      </div>

      {/* Agent list — scrollable */}
      <div className="flex-1 overflow-y-auto min-h-0 space-y-0.5 pr-0.5">
        {visible.map(agent => (
          <AgentRow
            key={agent.name}
            agent={agent}
            status={statusMap[agent.name] || 'idle'}
            expanded={expanded === agent.name}
            onClick={() => setExpanded(expanded === agent.name ? null : agent.name)}
          />
        ))}
      </div>
    </div>
  )
}
