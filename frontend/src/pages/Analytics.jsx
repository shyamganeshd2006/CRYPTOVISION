import { useState } from 'react'
import CorrelationHeatmap from '../components/CorrelationHeatmap'
import DataTable from '../components/DataTable'
import { ErrorState, Skeleton } from '../components/ui'
import VolatilityChart from '../components/VolatilityChart'
import { useApi } from '../hooks/useApi'
import { formatMoney, formatPct, pctColor } from '../utils/format'

const usd = (v) => formatMoney(v, 'USD')
const num = (v) => v?.toFixed(2) ?? '—'
const pct = (v) => <span className={pctColor(v)}>{formatPct(v)}</span>
const plain = (v) => (v == null ? '—' : `${v.toFixed(2)}%`)

export default function Analytics() {
  const [days, setDays] = useState(365)
  const { data, error, loading, retry } = useApi(`/analytics/summary?days=${days}`)

  if (loading) return <Skeleton className="h-96" />
  if (!data) return <ErrorState message={error} onRetry={retry} />

  const name = ['Coin', (r) => data.names[r.coin_id]]
  const col = (label, key, format) => [label, (r) => format(r[key])]
  const pairs = (list) =>
    list.map((p) => `${data.names[p.a]} & ${data.names[p.b]} (${p.value.toFixed(2)})`).join(', ') || 'None found'

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-semibold">Advanced Analytics</h2>
          <p className="text-sm text-slate-400">USD · data as of {data.as_of}</p>
        </div>
        <select aria-label="Period" value={days} onChange={(e) => setDays(Number(e.target.value))}
                className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-sm">
          <option value={30}>Last 30 days</option>
          <option value={90}>Last 90 days</option>
          <option value={365}>Last 365 days</option>
        </select>
      </div>

      <DataTable title="Descriptive statistics" rows={data.coins} columns={[
        name, col('Mean', 'mean', usd), col('Median', 'median', usd), col('Min', 'min', usd),
        col('Max', 'max', usd), col('Std dev', 'std', num), col('Variance', 'variance', num),
        col('Avg daily return', 'avg_return', pct), col('Best day', 'best_day', pct),
        col('Worst day', 'worst_day', pct)]} />

      <DataTable title="Risk (based on the past)" rows={data.coins} columns={[
        name, col('Daily vol', 'daily_volatility', plain), col('Annual vol', 'annual_volatility', plain),
        col('Max drawdown', 'max_drawdown', pct), col('Downside dev', 'downside_deviation', plain),
        col('VaR 95% (1 day)', 'var_95', plain), col('Sharpe', 'sharpe', num),
        col('Sortino', 'sortino', num)]} />

      <DataTable title="Returns" rows={data.coins} columns={[
        name, ...['1d', '7d', '30d', '90d', '1y'].map((k) => [k, (r) => pct(r.returns[k])])]} />

      <DataTable title="Performance ranking (average rank of 7d, 30d, 90d, 1y returns)"
                 rows={data.ranking}
                 columns={[['#', (r) => data.ranking.indexOf(r) + 1], name,
                   col('Average rank', 'average_rank', num)]} />

      <VolatilityChart />
      <CorrelationHeatmap data={data.correlation} names={data.names} />

      <div className="space-y-2 rounded-xl border border-slate-800 bg-slate-900 p-5 text-sm">
        <h3 className="text-base font-semibold">Diversification observations</h3>
        <p><b>Strong positive (≥ 0.7):</b> {pairs(data.correlation.strong_positive)}</p>
        <p><b>Strong negative (≤ −0.7):</b> {pairs(data.correlation.strong_negative)}</p>
        <p><b>Lowest correlation:</b> {pairs(data.correlation.lowest)}</p>
        <p className="text-slate-400">
          Highly correlated coins tend to move together, so holding both adds less diversification.
          Past correlation and risk measures do not guarantee future behaviour.
        </p>
      </div>
    </div>
  )
}