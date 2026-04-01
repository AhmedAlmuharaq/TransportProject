import { AreaChart, Area, Tooltip, ResponsiveContainer } from 'recharts'
import { useState, useEffect } from 'react'

function KpiCard({ label, value, unit, color, sparkData }) {
  return (
    <div className="glass rounded-xl p-3 flex flex-col gap-1">
      <div className="text-xs text-slate-500 tracking-wider">{label}</div>
      <div className="flex items-end gap-1">
        <span className="text-xl font-bold" style={{ color }}>{value}</span>
        <span className="text-xs text-slate-500 mb-0.5">{unit}</span>
      </div>
      {sparkData && (
        <ResponsiveContainer width="100%" height={28}>
          <AreaChart data={sparkData} margin={{ top: 0, right: 0, left: 0, bottom: 0 }}>
            <defs>
              <linearGradient id={`g-${label}`} x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={color} stopOpacity={0.4} />
                <stop offset="100%" stopColor={color} stopOpacity={0} />
              </linearGradient>
            </defs>
            <Area
              type="monotone"
              dataKey="v"
              stroke={color}
              strokeWidth={1.5}
              fill={`url(#g-${label})`}
              dot={false}
              isAnimationActive={false}
            />
            <Tooltip
              contentStyle={{ display: 'none' }}
              cursor={{ stroke: color, strokeWidth: 1, strokeDasharray: '3 3' }}
            />
          </AreaChart>
        </ResponsiveContainer>
      )}
    </div>
  )
}

function GaugeArc({ value, max = 100, color, label }) {
  const pct = Math.min(1, value / max)
  const r = 36
  const circ = Math.PI * r
  const dash = pct * circ

  return (
    <div className="glass rounded-xl p-3 flex flex-col items-center gap-1">
      <div className="text-xs text-slate-500 tracking-wider">{label}</div>
      <svg width="80" height="44" viewBox="0 0 80 44">
        <path
          d={`M 4 40 A 36 36 0 0 1 76 40`}
          fill="none" stroke="#1e2130" strokeWidth="8" strokeLinecap="round"
        />
        <path
          d={`M 4 40 A 36 36 0 0 1 76 40`}
          fill="none"
          stroke={color}
          strokeWidth="8"
          strokeLinecap="round"
          strokeDasharray={`${dash} ${circ}`}
          style={{ filter: `drop-shadow(0 0 4px ${color})` }}
        />
        <text x="40" y="38" textAnchor="middle" fill="white" fontSize="12" fontWeight="bold">
          {value}
        </text>
      </svg>
    </div>
  )
}

function BarProgress({ label, value, max, color }) {
  const pct = Math.min(100, (value / max) * 100)
  return (
    <div className="glass rounded-xl p-3">
      <div className="flex justify-between mb-1">
        <span className="text-xs text-slate-500">{label}</span>
        <span className="text-xs font-bold" style={{ color }}>{value}</span>
      </div>
      <div className="h-1.5 bg-slate-800 rounded-full overflow-hidden">
        <div
          className="h-full rounded-full transition-all duration-700"
          style={{ width: `${pct}%`, background: color, boxShadow: `0 0 6px ${color}88` }}
        />
      </div>
    </div>
  )
}

const HISTORY_LEN = 20

export default function MetricsPanel({ metrics }) {
  const [history, setHistory] = useState(() =>
    Array.from({ length: HISTORY_LEN }, () => ({ v: 0 }))
  )

  useEffect(() => {
    if (!metrics) return
    setHistory(prev => [...prev.slice(-(HISTORY_LEN - 1)), { v: metrics.co2_saved_kg_today || 0 }])
  }, [metrics?.co2_saved_kg_today])

  if (!metrics) return (
    <div className="flex items-center justify-center h-full text-slate-600 text-sm">
      Waiting for data…
    </div>
  )

  return (
    <div className="flex flex-col gap-2 overflow-y-auto h-full pr-0.5">
      <div className="text-xs font-bold text-slate-400 tracking-widest px-1">KPI METRICS</div>

      <div className="grid grid-cols-2 gap-2">
        <KpiCard
          label="CO₂ SAVED TODAY"
          value={metrics.co2_saved_kg_today}
          unit="kg"
          color="#10b981"
          sparkData={history}
        />
        <GaugeArc
          label="ECO SCORE"
          value={metrics.eco_score_avg}
          color="#a78bfa"
        />
      </div>

      <div className="grid grid-cols-2 gap-2">
        <KpiCard
          label="INCIDENTS"
          value={metrics.active_incidents}
          unit="active"
          color="#f43f5e"
        />
        <KpiCard
          label="ROUTES OPT."
          value={metrics.routes_optimized}
          unit="lines"
          color="#06b6d4"
        />
      </div>

      <BarProgress
        label="DELIVERIES COMPLETED"
        value={metrics.deliveries_completed}
        max={200}
        color="#f59e0b"
      />
      <BarProgress
        label="FREIGHT LOADS ACTIVE"
        value={metrics.freight_loads_active}
        max={50}
        color="#06b6d4"
      />
      <BarProgress
        label="RENEWABLE ENERGY"
        value={metrics.renewable_energy_pct}
        max={100}
        color="#10b981"
      />

      <div className="grid grid-cols-2 gap-2">
        <KpiCard label="FLEET SIZE"    value={metrics.fleet_size}    unit="veh"  color="#94a3b8" />
        <KpiCard label="ON-TIME"       value={metrics.on_time_pct}   unit="%"    color="#10b981" />
      </div>
    </div>
  )
}
