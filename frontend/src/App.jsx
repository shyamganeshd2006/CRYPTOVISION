import { Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import { EmptyState } from './components/ui'
import MarketOverview from './pages/MarketOverview'

const soon = (title, phase) => <EmptyState title={title} message={`Coming in Phase ${phase}.`} />

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<MarketOverview />} />
        <Route path="/portfolio" element={soon('My Portfolio', 7)} />
        <Route path="/analytics" element={soon('Advanced Analytics', 8)} />
        <Route path="/intelligence" element={soon('Market Intelligence', 9)} />
        <Route path="/history" element={soon('Historical Charts', 10)} />
      </Route>
    </Routes>
  )
}