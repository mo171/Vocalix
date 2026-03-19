'use client'

import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  Tooltip,
} from 'recharts'

const data = [
  { s: 'S1', fluency: 55, pronunciation: 48 },
  { s: 'S2', fluency: 60, pronunciation: 54 },
  { s: 'S3', fluency: 58, pronunciation: 62 },
  { s: 'S4', fluency: 70, pronunciation: 65 },
  { s: 'S5', fluency: 72, pronunciation: 68 },
]

export default function ImprovementInsights() {
  return (
    <div
      className="flex flex-col gap-4 rounded-[20px] p-5 transition-transform duration-200 hover:-translate-y-0.5"
      style={{ background: '#dfe5fb', boxShadow: 'inset 0 0 0 1px rgba(74,64,224,0.06)' }}
    >
      <h3
        className="font-display font-bold text-sm"
        style={{ color: '#282f3f' }}
      >
        Improvement Insights
      </h3>

      {/* Mini area chart */}
      <ResponsiveContainer width="100%" height={86}>
        <AreaChart data={data} margin={{ top: 4, right: 4, left: -10, bottom: 0 }}>
          <defs>
            <linearGradient id="fluencyGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#4a40e0" stopOpacity={0.15} />
              <stop offset="95%" stopColor="#4a40e0" stopOpacity={0} />
            </linearGradient>
            <linearGradient id="pronGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#fd8bca" stopOpacity={0.15} />
              <stop offset="95%" stopColor="#fd8bca" stopOpacity={0} />
            </linearGradient>
          </defs>
          <XAxis
            dataKey="s"
            tick={{ fontSize: 9, fill: '#a6adc1' }}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip
            contentStyle={{
              background: '#fff',
              border: '1px solid rgba(166,173,193,0.2)',
              borderRadius: '10px',
              fontSize: '11px',
            }}
          />
          <Area
            type="monotone"
            dataKey="fluency"
            stroke="#4a40e0"
            strokeWidth={2}
            fill="url(#fluencyGrad)"
            dot={false}
          />
          <Area
            type="monotone"
            dataKey="pronunciation"
            stroke="#fd8bca"
            strokeWidth={2}
            fill="url(#pronGrad)"
            dot={false}
          />
        </AreaChart>
      </ResponsiveContainer>

      {/* Stat badges */}
      <div className="grid grid-cols-2 gap-3">
        <div className="flex flex-col gap-0.5 rounded-xl bg-white p-3 transition-transform duration-200 hover:-translate-y-px">
          <span
            className="text-[10px] font-bold uppercase tracking-widest"
            style={{ color: '#a6adc1' }}
          >
            Fluency
          </span>
          <span
            className="font-display font-extrabold text-xl"
            style={{ color: '#4a40e0' }}
          >
            +12%
          </span>
        </div>
        <div className="flex flex-col gap-0.5 rounded-xl bg-white p-3 transition-transform duration-200 hover:-translate-y-px">
          <span
            className="text-[10px] font-bold uppercase tracking-widest"
            style={{ color: '#a6adc1' }}
          >
            Pronunciation
          </span>
          <span
            className="font-display font-extrabold text-xl"
            style={{ color: '#fd8bca' }}
          >
            +8%
          </span>
        </div>
      </div>
    </div>
  )
}