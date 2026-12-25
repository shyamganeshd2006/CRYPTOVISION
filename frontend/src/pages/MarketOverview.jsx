import { useState } from 'react'
import ChangeChart from '../components/ChangeChart'
import MarketTable from '../components/MarketTable'
import { EmptyState, ErrorState, KpiCard, Skeleton } from '../components/ui'
import { useApi } from '../hooks/useApi'
import { useSettings } from '../hooks/useSettings'
import { formatCompact, formatPct, formatTime } from '../utils/format'

export default function MarketOverview() {
  const { currency, refresh } = useSettings()
  const { data, error, loading, retry } = useApi('/market', refresh)
  const [search, setSearch] = useState('')

  if (loading) return <Skeleton className="h-96" />
  if (!data) return <ErrorState message={error} onRetry={retry} />

  const { coins, usd_inr_rate: rate } = data
  const factor = currency === 'USD' ? 1 : rate
  const total = (key) =>
    factor ? coins.reduce((sum, c) => sum + (c[key] ?? 0), 0) * factor : null

  const ranked = coins.filter((c) => c.change_24h_pct != null)
    .sort((a, b) => b.change_24h_pct - a.change_24h_pct)
  const best = ranked[0]
  const worst = ranked[ranked.length - 1]

  const term = search.trim().toLowerCase()
  const shown = coins.filter((c) =>
    c.name.toLowerCase().includes(term) || c.symbol.toLowerCase().includes(term))

  return (
    <div className="space-y-5">
      <div>
        <h2 className="text-2xl font-semibold">Market Overview</h2>
        <p className="mt-1 text-sm text-slate-400">
          <span className={data.is_stale || error ? 'text-amber-400' : 'text-emerald-400'}>
            ● {data.is_stale || error ? 'Stale data' : 'Data available'}
          </span>
          {' · '}Updated {formatTime(data.fetched_at)}
          {rate && ` · USD/INR ${rate} (${data.rate_date})`}
          {' · '}Data by CoinGecko
        </p>
      </div>
      {error && <ErrorState message={error} onRetry={retry} />}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard label="Top 10 market cap" value={formatCompact(total('market_cap_usd'), currency)} />
        <KpiCard label="Top 10 volume (24h)" value={formatCompact(total('volume_usd'), currency)} />
        <KpiCard label="Best in 24h" value={best?.name ?? '—'} hint={formatPct(best?.change_24h_pct)} />
        <KpiCard label="Weakest in 24h" value={worst?.name ?? '—'} hint={formatPct(worst?.change_24h_pct)} />
      </div>

      <input value={search} onChange={(e) => setSearch(e.target.value)}
             placeholder="Search by name or symbol"
             className="w-full max-w-sm rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm" />
      {shown.length
        ? <MarketTable coins={shown} currency={currency} rate={rate} />
        : <EmptyState title="No matches" message="Try another name or symbol." />}

      <ChangeChart coins={coins} />
    </div>
  )
}