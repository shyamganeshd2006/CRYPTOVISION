import { ErrorState, KpiCard, Skeleton } from '../components/ui'
import { useApi } from '../hooks/useApi'
import { useSettings } from '../hooks/useSettings'
import { formatMoney, formatTime } from '../utils/format'

export default function MarketOverview() {
  const { currency, refresh } = useSettings()
  const { data, error, loading, retry } = useApi('/market', refresh)

  if (loading) return <Skeleton />
  if (!data) return <ErrorState message={error} onRetry={retry} />

  const top = data.coins[0]
  const price = currency === 'INR' ? top.price_inr : top.price_usd

  return (
    <div className="space-y-4">
      <h2 className="text-2xl font-semibold">Market Overview</h2>
      {error && <ErrorState message={error} onRetry={retry} />}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard label={`${top.name} price`} value={formatMoney(price, currency)} />
        <KpiCard label="USD to INR" value={data.usd_inr_rate ?? '—'}
                 hint={`Daily rate, ${data.rate_date ?? 'unavailable'}`} />
        <KpiCard label="Last updated" value={formatTime(data.fetched_at)} />
        <KpiCard label="Data status" value={data.is_stale ? 'Stale' : 'Up to date'}
                 hint="CoinGecko, periodic polling" />
      </div>
    </div>
  )
}