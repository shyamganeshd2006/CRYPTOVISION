import { useState } from 'react'
import { Area, AreaChart, Bar, BarChart, Legend, Line, LineChart, ResponsiveContainer,
  Tooltip, XAxis, YAxis } from 'recharts'
import CandlestickChart from '../components/CandlestickChart'
import { ErrorState, Skeleton } from '../components/ui'
import VolatilityChart from '../components/VolatilityChart'
import { useApi } from '../hooks/useApi'
import { useSettings } from '../hooks/useSettings'
import { formatCompact, formatMoney, formatPct } from '../utils/format'

const RANGES = [[1, '24h'], [7, '7d'], [30, '30d'], [90, '90d'], [365, '1y']]
const COLORS = ['#34d399', '#60a5fa', '#fbbf24', '#f472b6', '#a78bfa']
const TIP = { contentStyle: { background: '#0f172a', border: '1px solid #334155' } }
const chip = (on) => `rounded-full border px-3 py-1 text-sm ${on ? 'border-emerald-500 text-emerald-300' : 'border-slate-700 text-slate-400'}`

const timeFormat = (days) => (value) =>
  new Date(value).toLocaleString('en-IN', days === 1
    ? { hour: '2-digit', minute: '2-digit' }
    : { day: '2-digit', month: 'short' })

function Panel({ title, state, children }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
      <h3 className="mb-3 font-semibold">{title}</h3>
      {state.loading && <Skeleton className="h-72" />}
      {state.error && <ErrorState message={state.error} onRetry={state.retry} />}
      {state.data && (state.data.length
        ? children(state.data)
        : <p className="text-slate-400">No data for this period.</p>)}
    </div>
  )
}

function Chart({ children }) {
  return <ResponsiveContainer width="100%" height={300}>{children}</ResponsiveContainer>
}

function CoinCharts({ coin, days, currency }) {
  const history = useApi(`/coins/${coin}/history?days=${days}&currency=${currency}`)
  const candles = useApi(`/coins/${coin}/ohlc?days=${days}&currency=${currency}`)
  const money = (v) => formatMoney(v, currency)
  const axis = (v) => formatCompact(v, currency)
  const time = timeFormat(days)
  const x = <XAxis dataKey="timestamp" tickFormatter={time} stroke="#94a3b8" fontSize={12} minTickGap={40} />
  const y = (domain) => <YAxis domain={domain} tickFormatter={axis} stroke="#94a3b8" fontSize={12} width={90} />
  const tip = <Tooltip formatter={money} labelFormatter={(v) => new Date(v).toLocaleString('en-IN')} {...TIP} />

  return (
    <div className="grid gap-4 xl:grid-cols-2">
      <Panel title="Price" state={history}>
        {(data) => <Chart><LineChart data={data}>{x}{y(['auto', 'auto'])}{tip}
          <Line dataKey="price" name="Price" stroke="#34d399" dot={false} /></LineChart></Chart>}
      </Panel>
      <Panel title="Candlestick (OHLC)" state={candles}>
        {(data) => <CandlestickChart data={data} money={money} axis={axis} time={time} />}
      </Panel>
      <Panel title="Trading volume (rolling 24h)" state={history}>
        {(data) => <Chart><BarChart data={data}>{x}{y([0, 'auto'])}{tip}
          <Bar dataKey="volume" name="Volume" fill="#60a5fa" /></BarChart></Chart>}
      </Panel>
      <Panel title="Market capitalisation" state={history}>
        {(data) => <Chart><AreaChart data={data}>{x}{y(['auto', 'auto'])}{tip}
          <Area dataKey="market_cap" name="Market cap" stroke="#a78bfa" fill="#a78bfa33" /></AreaChart></Chart>}
      </Panel>
    </div>
  )
}

function Comparison({ ids, names, days, currency }) {
  const state = useApi(`/compare?ids=${ids.join(',')}&days=${days}&currency=${currency}`)
  return (
    <Panel title="Comparative performance (% change from start)" state={state}>
      {(data) => (
        <Chart>
          <LineChart data={data}>
            <XAxis dataKey="timestamp" tickFormatter={timeFormat(days)} stroke="#94a3b8" fontSize={12} minTickGap={40} />
            <YAxis unit="%" stroke="#94a3b8" fontSize={12} />
            <Tooltip formatter={(v) => formatPct(v)} labelFormatter={(v) => new Date(v).toLocaleString('en-IN')} {...TIP} />
            <Legend />
            {ids.map((id, i) => <Line key={id} dataKey={id} name={names[id]} stroke={COLORS[i]} dot={false} />)}
          </LineChart>
        </Chart>
      )}
    </Panel>
  )
}

export default function HistoricalCharts() {
  const { currency } = useSettings()
  const { data: coins, error, loading, retry } = useApi('/portfolio/coins')
  const [days, setDays] = useState(30)
  const [coin, setCoin] = useState('bitcoin')
  const [compared, setCompared] = useState(['bitcoin', 'ethereum'])

  if (loading) return <Skeleton className="h-96" />
  if (!coins) return <ErrorState message={error} onRetry={retry} />

  const names = Object.fromEntries(coins.map((c) => [c.coin_id, c.name]))
  const toggle = (id) => setCompared((old) =>
    old.includes(id)
      ? (old.length > 1 ? old.filter((c) => c !== id) : old)
      : (old.length < 5 ? [...old, id] : old))

  return (
    <div className="space-y-5">
      <h2 className="text-2xl font-semibold">Historical Charts</h2>
      <div className="flex flex-wrap items-center gap-2">
        {RANGES.map(([value, label]) => (
          <button key={value} onClick={() => setDays(value)} className={chip(days === value)}>{label}</button>
        ))}
        <select aria-label="Coin" value={coin} onChange={(e) => setCoin(e.target.value)}
                className="ml-auto rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-sm">
          {coins.map((c) => <option key={c.coin_id} value={c.coin_id}>{c.name}</option>)}
        </select>
      </div>

      <CoinCharts key={`${coin}-${days}-${currency}`} coin={coin} days={days} currency={currency} />

      <div>
        <p className="mb-2 text-sm text-slate-400">Compare up to 5 coins</p>
        <div className="flex flex-wrap gap-2">
          {coins.map((c) => (
            <button key={c.coin_id} onClick={() => toggle(c.coin_id)}
                    className={chip(compared.includes(c.coin_id))}>{c.name}</button>
          ))}
        </div>
      </div>
      <Comparison key={`${compared}-${days}-${currency}`} ids={compared} names={names}
                  days={days} currency={currency} />

      <VolatilityChart days={days} />
      <p className="text-sm text-slate-500">
        Volatility uses stored daily data (at least 30 points are shown). Data by CoinGecko.
      </p>
    </div>
  )
}