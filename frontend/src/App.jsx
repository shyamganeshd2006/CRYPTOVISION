import { lazy } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import Protected from './components/Protected'
const MarketOverview = lazy(() => import('./pages/MarketOverview'))
const Portfolio = lazy(() => import('./pages/Portfolio'))
const Analytics = lazy(() => import('./pages/Analytics'))
const Intelligence = lazy(() => import('./pages/Intelligence'))
const HistoricalCharts = lazy(() => import('./pages/HistoricalCharts'))
const ResetPassword = lazy(() => import('./pages/ResetPassword'))
export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<MarketOverview />} />
        <Route path="/portfolio" element={<Protected><Portfolio /></Protected>} />
        <Route path="/analytics" element={<Analytics />} />
        <Route path="/intelligence" element={<Intelligence />} />
        <Route path="/history" element={<HistoricalCharts />} />
        <Route path="/reset-password" element={<ResetPassword />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}