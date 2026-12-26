import { Suspense } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import { useSettings } from '../hooks/useSettings'
import ErrorBoundary from './ErrorBoundary'
import { Skeleton } from './ui'

const LINKS = [
  ['/', 'Market Overview'],
  ['/portfolio', 'My Portfolio'],
  ['/analytics', 'Advanced Analytics'],
  ['/intelligence', 'Market Intelligence'],
  ['/history', 'Historical Charts'],
]
const SELECT = 'rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-sm'

export default function Layout() {
  const { currency, setCurrency, refresh, setRefresh } = useSettings()
  const { pathname } = useLocation()

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 md:flex">
      <aside className="border-slate-800 p-4 md:w-60 md:border-r">
        <h1 className="mb-6 text-xl font-bold text-emerald-400">CryptoVision</h1>
        <nav className="flex gap-1 overflow-x-auto md:flex-col">
          {LINKS.map(([to, label]) => (
            <NavLink key={to} to={to} end className={({ isActive }) =>
              `whitespace-nowrap rounded-lg px-3 py-2 text-sm ${
                isActive ? 'bg-emerald-500/15 text-emerald-300' : 'text-slate-400 hover:bg-slate-900'}`}>
              {label}
            </NavLink>
          ))}
        </nav>
      </aside>

      <div className="min-w-0 flex-1">
        <header className="flex justify-end gap-3 border-b border-slate-800 p-4">
          <select aria-label="Currency" className={SELECT} value={currency}
                  onChange={(e) => setCurrency(e.target.value)}>
            <option value="INR">INR ₹</option>
            <option value="USD">USD $</option>
          </select>
          <select aria-label="Refresh interval" className={SELECT} value={refresh}
                  onChange={(e) => setRefresh(Number(e.target.value))}>
            <option value={300}>Refresh: 5 min</option>
            <option value={600}>Refresh: 10 min</option>
            <option value={0}>Refresh: off</option>
          </select>
        </header>
        <main className="p-6">
          <ErrorBoundary key={pathname}>
            <Suspense fallback={<Skeleton className="h-96" />}>
              <Outlet />
            </Suspense>
          </ErrorBoundary>
        </main>
      </div>
    </div>
  )
}