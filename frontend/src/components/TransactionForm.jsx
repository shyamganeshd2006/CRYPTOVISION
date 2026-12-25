import { useState } from 'react'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

const INPUT = 'rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm'
const EMPTY = { coin_id: '', quantity: '', purchase_price: '', currency: 'INR', fee: '0', purchase_date: '' }

export default function TransactionForm({ onSaved }) {
  const { data: coins } = useApi('/portfolio/coins')
  const [form, setForm] = useState(EMPTY)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const bind = (name) => ({
    name, value: form[name], required: true, className: INPUT,
    onChange: (e) => setForm({ ...form, [name]: e.target.value }),
  })

  async function submit(e) {
    e.preventDefault()
    setSaving(true)
    setError('')
    try {
      await api.post('/portfolio/transactions', form)
      setForm(EMPTY)
      onSaved()
    } catch (err) {
      const detail = err.response?.data?.detail
      setError(Array.isArray(detail) ? detail[0].msg : detail ?? 'Could not save')
    } finally {
      setSaving(false)
    }
  }

  return (
    <form onSubmit={submit} className="grid gap-3 rounded-xl border border-slate-800 bg-slate-900 p-5 md:grid-cols-3">
      <label className="grid gap-1 text-sm text-slate-400">Coin
        <select {...bind('coin_id')}>
          <option value="">Select</option>
          {coins?.map((c) => <option key={c.coin_id} value={c.coin_id}>{c.name}</option>)}
        </select>
      </label>
      <label className="grid gap-1 text-sm text-slate-400">Quantity
        <input type="number" step="any" min="0" {...bind('quantity')} />
      </label>
      <label className="grid gap-1 text-sm text-slate-400">Price per coin
        <input type="number" step="any" min="0" {...bind('purchase_price')} />
      </label>
      <label className="grid gap-1 text-sm text-slate-400">Currency paid
        <select {...bind('currency')}><option>INR</option><option>USD</option></select>
      </label>
      <label className="grid gap-1 text-sm text-slate-400">Fee
        <input type="number" step="any" min="0" {...bind('fee')} />
      </label>
      <label className="grid gap-1 text-sm text-slate-400">Purchase date
        <input type="date" {...bind('purchase_date')} />
      </label>
      {error && <p className="text-sm text-red-400 md:col-span-3">{error}</p>}
      <button disabled={saving} className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium disabled:opacity-50">
        {saving ? 'Saving...' : 'Add purchase'}
      </button>
    </form>
  )
}