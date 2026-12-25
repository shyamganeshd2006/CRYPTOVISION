export function formatMoney(value, currency) {
  if (value == null) return '—'
  return new Intl.NumberFormat(currency === 'INR' ? 'en-IN' : 'en-US', {
    style: 'currency',
    currency,
    maximumFractionDigits: value < 10 ? 4 : 2,
  }).format(value)
}

export const formatTime = (iso) => (iso ? new Date(iso).toLocaleString('en-IN') : '—')
export function formatCompact(value, currency) {
  if (value == null) return '—'
  return new Intl.NumberFormat(currency === 'INR' ? 'en-IN' : 'en-US', {
    style: 'currency', currency, notation: 'compact', maximumFractionDigits: 2,
  }).format(value)
}

export const formatPct = (v) => (v == null ? '—' : `${v > 0 ? '+' : ''}${v.toFixed(2)}%`)

export const pctColor = (v) =>
  v == null || v === 0 ? 'text-slate-400' : v > 0 ? 'text-emerald-400' : 'text-red-400'