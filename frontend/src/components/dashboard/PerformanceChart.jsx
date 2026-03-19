'use client'

import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts'

const data = [
  { day: 'MON', fluency: 55, pronunciation: 48 },
  { day: 'TUE', fluency: 60, pronunciation: 52 },
  { day: 'WED', fluency: 52, pronunciation: 58 },
  { day: 'THU', fluency: 68, pronunciation: 62 },
  { day: 'FRI', fluency: 74, pronunciation: 65 },
  { day: 'SAT', fluency: 70, pronunciation: 72 },
  { day: 'SUN', fluency: 78, pronunciation: 70 },
]

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div
      className="px-3 py-2 rounded-xl text-xs"
      style={{
        background: '#ffffff',
        boxShadow: '0 4px 20px 0 rgba(74,64,224,0.12)',
        border: '1px solid rgba(166,173,193,0.15)',
      }}
    >
      <p className="font-bold mb-1" style={{ color: '#282f3f' }}>{label}</p>
      {payload.map((p) => (
        <p key={p.dataKey} style={{ color: p.color }}>
          {p.dataKey === 'fluency' ? 'Fluency' : 'Pronunciation'}: {p.value}
        </p>
      ))}
    </div>
  )
}

export default function PerformanceChart() {
  return (
    <div
      className="rounded-2xl p-5 transition-transform duration-200 hover:-translate-y-0.5"
      style={{ background: '#ffffff', boxShadow: '0 2px 12px 0 rgba(74,64,224,0.06)' }}
    >
      <div className="flex items-center justify-between mb-4">
        <h3 className="font-display font-bold text-sm" style={{ color: '#282f3f' }}>
          Performance
        </h3>
        <span
          className="text-[11px] font-semibold px-3 py-1 rounded-full"
          style={{ background: '#e8e7ff', color: '#4a40e0' }}
        >
          This Week
        </span>
      </div>

      <ResponsiveContainer width="100%" height={130}>
        <LineChart data={data} margin={{ top: 4, right: 4, left: -28, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(166,173,193,0.15)" vertical={false} />
          <XAxis
            dataKey="day"
            tick={{ fontSize: 9, fill: '#a6adc1', fontFamily: 'Inter' }}
            axisLine={false}
            tickLine={false}
            dy={6}
          />
          <YAxis hide />
          <Tooltip content={<CustomTooltip />} />
          <Line
            type="monotone"
            dataKey="fluency"
            stroke="#4a40e0"
            strokeWidth={2.5}
            dot={false}
            activeDot={{ r: 4, fill: '#4a40e0' }}
          />
          <Line
            type="monotone"
            dataKey="pronunciation"
            stroke="#fd8bca"
            strokeWidth={2.5}
            dot={false}
            activeDot={{ r: 4, fill: '#fd8bca' }}
          />
        </LineChart>
      </ResponsiveContainer>

      {/* Legend */}
      <div className="flex items-center gap-4 mt-3">
        {[
          { color: '#4a40e0', label: 'Fluency' },
          { color: '#fd8bca', label: 'Pronunciation' },
        ].map((l) => (
          <div key={l.label} className="flex items-center gap-1.5">
            <div className="w-2.5 h-2.5 rounded-full" style={{ background: l.color }} />
            <span className="text-[11px] font-medium" style={{ color: '#545b6d' }}>{l.label}</span>
          </div>
        ))}
      </div>
    </div>
  )
}