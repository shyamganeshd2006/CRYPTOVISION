import { Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import { EmptyState } from './components/ui'
import MarketOverview from './pages/MarketOverview'
import Portfolio from './pages/Portfolio'
import Analytics from './pages/Analytics'
import Intelligence from './pages/Intelligence'
import HistoricalCharts from './pages/HistoricalCharts'
const soon = (title, phase) => <EmptyState title={title} message={`Coming in Phase ${phase}.`} />

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<MarketOverview />} />
        <Route path="/portfolio" element={<Portfolio />} />
        <Route path="/analytics" element={<Analytics />} />
        <Route path="/intelligence" element={<Intelligence />} />
        <Route path="/history" element={<HistoricalCharts />} />
        
      </Route>
    </Routes>
  )
}