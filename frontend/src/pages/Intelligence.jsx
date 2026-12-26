import { useState } from 'react'
import { ErrorState, Skeleton } from '../components/ui'
import { useApi } from '../hooks/useApi'
import { useSettings } from '../hooks/useSettings'
import { formatTime } from '../utils/format'
import QualityLog from '../components/QualityLog'
export default function Intelligence() {
  const { refresh } = useSettings()
  const { data, error, loading, retry } = useApi('/insights', refresh)
  const [filter, setFilter] = useState('All')

  if (loading) return <Skeleton className="h-96" />
  if (!data) return <ErrorState message={error} onRetry={retry} />

  const categories = ['All', ...new Set(data.insights.map((i) => i.category))]
  const shown = data.insights.filter((i) => filter === 'All' || i.category === filter)

  return (
    <div className="space-y-5">
      <div>
        <h2 className="text-2xl font-semibold">Market Intelligence</h2>
        <p className="text-sm text-slate-400">
          Market data: {formatTime(data.market_fetched_at)}{data.is_stale && ' (stale)'} · History up to {data.history_as_of}
        </p>
      </div>
      {error && <ErrorState message={error} onRetry={retry} />}

      <div className="flex flex-wrap gap-2">
        {categories.map((c) => (
          <button key={c} onClick={() => setFilter(c)}
                  className={`rounded-full border px-3 py-1 text-sm ${filter === c ? 'border-emerald-500 text-emerald-300' : 'border-slate-700 text-slate-400'}`}>
            {c}
          </button>
        ))}
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {shown.map((i) => (
          <div key={i.category + i.title} className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <p className="text-xs uppercase text-emerald-400">{i.category}</p>
            <h3 className="mt-1 font-semibold">{i.title}</h3>
            <p className="mt-2 text-sm text-slate-300">{i.text}</p>
          </div>
        ))}
      </div>

      <div className="rounded-xl border border-slate-800 bg-slate-900 p-5 text-sm">
        <h3 className="mb-2 text-base font-semibold">Data quality log</h3>
        {data.quality.length === 0 && <p>No issues logged.</p>}
        {data.quality.map((q) => (
          <p key={`${q.coin_id}-${q.issue_type}`} className="border-t border-slate-800 py-1">
            {q.coin_id ?? 'general'} · {q.issue_type.replace('_', ' ')}: {q.count}
          </p>
        ))}
      </div>
        <QualityLog />
      <p className="text-sm text-slate-500">
        These are observations about past data, not predictions or investment advice.
      </p>
    </div>
  )
}