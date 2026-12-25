import PortfolioCharts from '../components/PortfolioCharts'
import TransactionForm from '../components/TransactionForm'
import { EmptyState, ErrorState, KpiCard, Skeleton } from '../components/ui'
import { useApi } from '../hooks/useApi'
import { useSettings } from '../hooks/useSettings'
import { api } from '../services/api'
import { formatMoney, formatPct } from '../utils/format'

export default function Portfolio() {
  const { currency, refresh } = useSettings()
  const { data, error, loading, retry } = useApi(`/portfolio?currency=${currency}`, refresh)

  async function remove(id) {
    if (!window.confirm('Delete this purchase?')) return
    try {
      await api.delete(`/portfolio/transactions/${id}`)
      retry()
    } catch {
      window.alert('Could not delete. Please try again.')
    }
  }

  const money = (v) => formatMoney(v, data.currency)

  return (
    <div className="space-y-5">
      <h2 className="text-2xl font-semibold">My Portfolio</h2>
      <TransactionForm onSaved={retry} />
      {loading && <Skeleton />}
      {error && <ErrorState message={error} onRetry={retry} />}
      {data && !data.transactions.length && (
        <EmptyState title="No holdings yet" message="Add your first purchase above." />
      )}
      {data?.transactions.length > 0 && (
        <>
          {data.uses_stored_prices && (
            <p className="text-sm text-amber-400">Some values use the last stored price, not a current one.</p>
          )}
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
            <KpiCard label="Total invested" value={money(data.total_invested)} />
            <KpiCard label="Current value" value={money(data.total_value)} />
            <KpiCard label="Unrealised profit/loss" value={money(data.pnl)} hint={formatPct(data.pnl_pct)} />
            <KpiCard label="Best holding" value={data.best ?? '—'} />
            <KpiCard label="Worst holding" value={data.worst ?? '—'} />
          </div>
          <PortfolioCharts holdings={data.holdings} history={data.history} currency={data.currency} />
          <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900 p-4">
            <h3 className="mb-2 font-semibold">Purchases</h3>
            <table className="w-full whitespace-nowrap text-sm">
              <tbody>
                {data.transactions.map((t) => (
                  <tr key={t.transaction_id} className="border-b border-slate-800">
                    <td className="py-2">{t.purchase_date}</td>
                    <td>{t.name}</td>
                    <td>{t.quantity} @ {formatMoney(t.purchase_price, t.currency)}</td>
                    <td>Fee {formatMoney(t.fee, t.currency)}</td>
                    <td className="text-right">
                      <button onClick={() => remove(t.transaction_id)} className="text-red-400">Delete</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  )
}