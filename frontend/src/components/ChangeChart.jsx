import { useState } from 'react'
import { Bar, BarChart, CartesianGrid, Cell, ReferenceLine, ResponsiveContainer,
  Tooltip, XAxis, YAxis } from 'recharts'
import { formatPct } from '../utils/format'

export default function ChangeChart({ coins }) {
  const [key, setKey] = useState('change_7d_pct')
  const data = coins
    .filter((c) => c[key] != null)
    .map((c) => ({ name: c.symbol.toUpperCase(), value: c[key] }))

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
      <div className="mb-4 flex items-center justify-between">
        <h3 className="font-semibold">Price change comparison</h3>
        <select aria-label="Period" value={key} onChange={(e) => setKey(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-900 px-2 py-1 text-sm">
          <option value="change_24h_pct">24 hours</option>
          <option value="change_7d_pct">7 days</option>
        </select>
      </div>
      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={data}>
          <CartesianGrid stroke="#1e293b" vertical={false} />
          <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} />
          <YAxis stroke="#94a3b8" fontSize={12} unit="%" />
          <Tooltip formatter={(v) => [formatPct(v), 'Change']} cursor={{ fill: '#1e293b' }}
                   contentStyle={{ background: '#0f172a', border: '1px solid #334155' }}
                   itemStyle={{ color: '#e2e8f0' }} />
          <ReferenceLine y={0} stroke="#475569" />
          <Bar dataKey="value">
            {data.map((d) => <Cell key={d.name} fill={d.value >= 0 ? '#34d399' : '#f87171'} />)}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}