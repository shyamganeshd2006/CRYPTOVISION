import { useState } from 'react'
import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { useApi } from '../hooks/useApi'
import { ErrorState, Skeleton } from './ui'

const COLORS = ['#34d399', '#60a5fa', '#fbbf24', '#f472b6', '#a78bfa', '#22d3ee', '#fb923c', '#e879f9', '#a3e635', '#f87171']

export default function VolatilityChart({ days }) {
  const [window, setWindow] = useState(30)
  const [selected, setSelected] = useState(['bitcoin', 'ethereum', 'solana'])
  const { data, error, loading, retry } = useApi(`/analytics/volatility?window=${window}`)

  if (loading) return <Skeleton className="h-80" />
  if (!data) return <ErrorState message={error} onRetry={retry} />

  const coins = Object.keys(data.names)
  const toggle = (c) =>
    setSelected((old) => (old.includes(c) ? old.filter((x) => x !== c) : [...old, c]))

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
      <div className="flex justify-between">
        <h3 className="font-semibold">Rolling volatility (daily, %)</h3>
        <select aria-label="Window" value={window} onChange={(e) => setWindow(Number(e.target.value))}
                className="rounded-lg border border-slate-700 bg-slate-900 px-2 py-1 text-sm">
          <option value={7}>7 days</option>
          <option value={30}>30 days</option>
        </select>
      </div>
      <div className="my-3 flex flex-wrap gap-2">
        {coins.map((c) => (
          <button key={c} onClick={() => toggle(c)}
                  className={`rounded-full border px-3 py-1 text-xs ${selected.includes(c) ? 'border-emerald-500 text-emerald-300' : 'border-slate-700 text-slate-500'}`}>
            {data.names[c]}
          </button>
        ))}
      </div>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={days ? data.series.slice(-Math.max(days, 30)) : data.series}>
          <XAxis dataKey="date" stroke="#94a3b8" fontSize={12} minTickGap={40} />
          <YAxis stroke="#94a3b8" fontSize={12} unit="%" />
          <Tooltip contentStyle={{ background: '#0f172a', border: '1px solid #334155' }} />
          {coins.map((c, i) => selected.includes(c) && (
            <Line key={c} dataKey={c} name={data.names[c]} stroke={COLORS[i % COLORS.length]} dot={false} />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}