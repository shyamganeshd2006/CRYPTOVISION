import { useState } from 'react'
import { useApi } from '../hooks/useApi'

export default function QualityLog() {
  const [page, setPage] = useState(1)
  const { data } = useApi(`/quality?page=${page}`)
  if (!data) return null
  const pages = Math.max(1, Math.ceil(data.total / data.page_size))
  const button = 'rounded-lg border border-slate-700 px-3 py-1 disabled:opacity-40'

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-5 text-sm">
      <h3 className="mb-2 text-base font-semibold">Recent quality issues</h3>
      {data.items.map((i) => (
        <p key={i.id} className="border-t border-slate-800 py-1">{i.coin_id}: {i.details}</p>
      ))}
      <div className="mt-3 flex items-center gap-3">
        <button className={button} disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</button>
        <span>Page {page} of {pages}</span>
        <button className={button} disabled={page >= pages} onClick={() => setPage(page + 1)}>Next</button>
      </div>
    </div>
  )
}