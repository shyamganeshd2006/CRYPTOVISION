import { useEffect, useState } from 'react'
import Login from '../pages/Login'
import { logout } from '../services/api'

export default function Protected({ children }) {
  const [signedIn, setSignedIn] = useState(() => !!localStorage.getItem('token'))

  useEffect(() => {
    const onLogout = () => setSignedIn(false)
    window.addEventListener('logout', onLogout)
    return () => window.removeEventListener('logout', onLogout)
  }, [])

  if (!signedIn) return <Login onLogin={() => setSignedIn(true)} />

  return (
    <>
      <div className="mb-3 flex justify-end gap-3 text-sm text-slate-400">
        {localStorage.getItem('email')}
        <button onClick={logout} className="text-emerald-400">Log out</button>
      </div>
      {children}
    </>
  )
}