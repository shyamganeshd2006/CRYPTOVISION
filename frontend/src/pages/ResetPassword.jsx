import { useState } from 'react'
import { Link } from 'react-router-dom'
import PasswordStrength from '../components/PasswordStrength'
import { api, logout } from '../services/api'

const INPUT = 'rounded-lg border border-slate-700 bg-slate-950 px-3 py-2'

export default function ResetPassword() {
  const [token] = useState(() => new URLSearchParams(window.location.hash.slice(1)).get('token'))
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [error, setError] = useState('')
  const [done, setDone] = useState('')

  async function submit(e) {
    e.preventDefault()
    if (password !== confirm) return setError('Passwords do not match')
    setError('')
    try {
      const { data } = await api.post('/auth/reset-password', { token, password })
      logout()
      setDone(data.message)
    } catch (err) {
      const detail = err.response?.data?.detail
      setError(typeof detail === 'string' ? detail : 'Could not reset the password')
    }
  }

  return (
    <form onSubmit={submit} className="mx-auto grid max-w-sm gap-3 rounded-xl border border-slate-800 bg-slate-900 p-6">
      <h2 className="text-xl font-semibold">New password</h2>
      {done ? (
        <>
          <p className="text-emerald-400">{done}</p>
          <Link to="/portfolio" className="text-cyan-400">Go to log in</Link>
        </>
      ) : (
        <>
          <input type="password" required minLength={8} placeholder="New password" className={INPUT}
                 value={password} onChange={(e) => setPassword(e.target.value)} />
          <PasswordStrength password={password} />
          <input type="password" required placeholder="Confirm password" className={INPUT}
                 value={confirm} onChange={(e) => setConfirm(e.target.value)} />
          {error && <p className="text-sm text-red-400">{error}</p>}
          <button className="rounded-lg bg-emerald-600 py-2 font-medium">Change password</button>
        </>
      )}
    </form>
  )
}