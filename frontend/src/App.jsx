import { useEffect, useState } from 'react'
import { api } from './services/api'

export default function App() {
  const [status, setStatus] = useState('Checking...')

  useEffect(() => {
    api.get('/health')
      .then(({ data }) =>
        setStatus(`Backend ${data.status}. CoinGecko key: ${data.coingecko_key_set ? 'set' : 'missing'}`))
      .catch(() => setStatus('Backend not reachable'))
  }, [])

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100 grid place-items-center">
      <div className="rounded-xl border border-slate-800 bg-slate-900 p-8 text-center">
        <h1 className="text-3xl font-bold text-emerald-400">CryptoVision</h1>
        <p className="mt-3 text-slate-300">{status}</p>
      </div>
    </main>
  )
}