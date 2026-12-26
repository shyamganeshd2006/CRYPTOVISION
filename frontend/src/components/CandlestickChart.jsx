import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

function Candle({ x, y, width, height, payload }) {
  const { open, high, low, close } = payload
  const scale = high === low ? 0 : height / (high - low)
  const color = close >= open ? '#34d399' : '#f87171'
  const middle = x + width / 2
  return (
    <g stroke={color} fill={color}>
      <line x1={middle} x2={middle} y1={y} y2={y + height} />
      <rect x={x} width={width} y={y + (high - Math.max(open, close)) * scale}
            height={Math.max(Math.abs(open - close) * scale, 1)} />
    </g>
  )
}

export default function CandlestickChart({ data, money, axis, time }) {
  const rows = data.map((d) => ({ ...d, range: [d.low, d.high] }))

  const Details = ({ active, payload }) => {
    if (!active || !payload?.length) return null
    const d = payload[0].payload
    return (
      <div className="rounded-lg border border-slate-700 bg-slate-900 p-2 text-xs">
        <p>{new Date(d.timestamp).toLocaleString('en-IN')}</p>
        {['open', 'high', 'low', 'close'].map((k) => <p key={k}>{k}: {money(d[k])}</p>)}
      </div>
    )
  }

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={rows}>
        <XAxis dataKey="timestamp" tickFormatter={time} stroke="#94a3b8" fontSize={12} minTickGap={40} />
        <YAxis domain={['dataMin', 'dataMax']} tickFormatter={axis} stroke="#94a3b8" fontSize={12} width={90} />
        <Tooltip content={<Details />} cursor={{ fill: '#1e293b' }} />
        <Bar dataKey="range" shape={<Candle />} isAnimationActive={false} />
      </BarChart>
    </ResponsiveContainer>
  )
}