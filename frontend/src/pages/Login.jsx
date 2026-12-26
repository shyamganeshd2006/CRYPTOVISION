import { useState } from 'react'
import PasswordStrength from '../components/PasswordStrength'
import { api } from '../services/api'

const INPUT = 'rounded-lg border border-slate-700 bg-slate-950 px-3 py-2'
const TITLES = { login: 'Log in', register: 'Create account', forgot: 'Forgot password' }
const BUTTONS = { login: 'Log in', register: 'Sign up', forgot: 'Send reset link' }

export default function Login({ onLogin }) {
  const [mode, setMode] = useState('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)

  const change = (next) => {
    setMode(next)
    setError('')
    setMessage('')
  }

  async function submit(e) {
    e.preventDefault()
    setBusy(true)
    setError('')
    setMessage('')
    try {
      if (mode === 'forgot') {
        const { data } = await api.post('/auth/forgot-password', { email })
        setMessage(data.message)
      } else {
        const { data } = await api.post(`/auth/${mode}`, { email, password })
        localStorage.setItem('token', data.access_token)
        localStorage.setItem('email', data.email)
        onLogin()
      }
    } catch (err) {
      const detail = err.response?.data?.detail
      setError(Array.isArray(detail) ? detail[0].msg : detail ?? 'Server not reachable')
    } finally {
      setBusy(false)
    }
  }

  return (
    <form onSubmit={submit} className="mx-auto grid max-w-sm gap-3 rounded-xl border border-slate-800 bg-slate-900 p-6">
      <h2 className="text-xl font-semibold">{TITLES[mode]}</h2>
      <input type="email" required placeholder="Email" className={INPUT}
             value={email} onChange={(e) => setEmail(e.target.value)} />
      {mode !== 'forgot' && (
        <input type="password" required minLength={8} placeholder="Password (8+ characters)" className={INPUT}
               value={password} onChange={(e) => setPassword(e.target.value)} />
      )}
      {mode === 'register' && <PasswordStrength password={password} />}
      {error && <p className="text-sm text-red-400">{error}</p>}
      {message && <p className="text-sm text-emerald-400">{message}</p>}
      <button disabled={busy} className="rounded-lg bg-emerald-600 py-2 font-medium disabled:opacity-50">
        {busy ? 'Please wait...' : BUTTONS[mode]}
      </button>
      {mode === 'login' && (
        <button type="button" onClick={() => change('forgot')} className="text-sm text-cyan-400">
          Forgot password?
        </button>
      )}
      <button type="button" onClick={() => change(mode === 'login' ? 'register' : 'login')}
              className="text-sm text-slate-400">
        {mode === 'login' ? 'New here? Create an account' : 'Back to log in'}
      </button>
    </form>
  )
}