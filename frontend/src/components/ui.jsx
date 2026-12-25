export function KpiCard({ label, value, hint }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
      <p className="text-sm text-slate-400">{label}</p>
      <p className="mt-2 text-2xl font-semibold tabular-nums">{value}</p>
      {hint && <p className="mt-1 text-xs text-slate-500">{hint}</p>}
    </div>
  )
}

export function Skeleton({ className = 'h-28' }) {
  return <div className={`animate-pulse rounded-xl bg-slate-800 ${className}`} />
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="rounded-xl border border-red-900 bg-red-950/40 p-5 text-red-300">
      <p>{message}</p>
      <button onClick={onRetry} className="mt-3 rounded-lg bg-red-900 px-3 py-1 text-sm text-white">
        Retry
      </button>
    </div>
  )
}

export function EmptyState({ title, message }) {
  return (
    <div className="rounded-xl border border-dashed border-slate-700 p-10 text-center">
      <h2 className="text-lg font-semibold">{title}</h2>
      <p className="mt-2 text-slate-400">{message}</p>
    </div>
  )
}