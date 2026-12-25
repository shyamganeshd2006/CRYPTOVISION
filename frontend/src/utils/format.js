export function formatMoney(value, currency) {
  if (value == null) return '—'
  return new Intl.NumberFormat(currency === 'INR' ? 'en-IN' : 'en-US', {
    style: 'currency',
    currency,
    maximumFractionDigits: value < 10 ? 4 : 2,
  }).format(value)
}

export const formatTime = (iso) => (iso ? new Date(iso).toLocaleString('en-IN') : '—')