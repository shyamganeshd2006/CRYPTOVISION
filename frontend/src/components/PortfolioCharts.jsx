import { Bar, BarChart, Cell, Legend, Line, LineChart, Pie, PieChart, ResponsiveContainer,
  Tooltip, XAxis, YAxis } from 'recharts'
import { formatCompact, formatMoney, formatPct } from '../utils/format'

const COLORS = ['#34d399', '#60a5fa', '#fbbf24', '#f472b6', '#a78bfa', '#22d3ee']
const TIP = { contentStyle: { background: '#0f172a', border: '1px solid #334155' },
  itemStyle: { color: '#e2e8f0' } }

function Panel({ title, children }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
      <h3 className="mb-3 font-semibold">{title}</h3>
      <ResponsiveContainer width="100%" height={260}>{children}</ResponsiveContainer>
    </div>
  )
}

export default function PortfolioCharts({ holdings, history, currency }) {
  const money = (v) => formatMoney(v, currency)
  const axis = (v) => formatCompact(v, currency)

  return (
    <div className="grid gap-4 xl:grid-cols-2">
      <Panel title="Allocation">
        <PieChart>
          <Pie data={holdings} dataKey="value" nameKey="name" innerRadius={60} outerRadius={95}>
            {holdings.map((h, i) => <Cell key={h.coin_id} fill={COLORS[i % COLORS.length]} />)}
          </Pie>
          <Tooltip formatter={money} {...TIP} />
          <Legend />
        </PieChart>
      </Panel>
      <Panel title="Invested vs current value">
        <BarChart data={holdings}>
          <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} />
          <YAxis stroke="#94a3b8" fontSize={12} width={80} tickFormatter={axis} />
          <Tooltip formatter={money} cursor={{ fill: '#1e293b' }} {...TIP} />
          <Legend />
          <Bar dataKey="invested" name="Invested" fill="#64748b" />
          <Bar dataKey="value" name="Current" fill="#34d399" />
        </BarChart>
      </Panel>
      <Panel title="Return by coin">
        <BarChart data={holdings}>
          <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} />
          <YAxis stroke="#94a3b8" fontSize={12} unit="%" />
          <Tooltip formatter={(v) => formatPct(v)} cursor={{ fill: '#1e293b' }} {...TIP} />
          <Bar dataKey="pnl_pct" name="Return">
            {holdings.map((h) => <Cell key={h.coin_id} fill={h.pnl_pct >= 0 ? '#34d399' : '#f87171'} />)}
          </Bar>
        </BarChart>
      </Panel>
      <Panel title="Value over time (last 365 days at most)">
        <LineChart data={history}>
          <XAxis dataKey="date" stroke="#94a3b8" fontSize={12} minTickGap={40} />
          <YAxis stroke="#94a3b8" fontSize={12} width={80} tickFormatter={axis} />
          <Tooltip formatter={money} {...TIP} />
          <Legend />
          <Line dataKey="value" name="Value" stroke="#34d399" dot={false} />
          <Line dataKey="invested" name="Invested" stroke="#64748b" dot={false} />
        </LineChart>
      </Panel>
    </div>
  )
}