import { formatCompact, formatMoney, formatPct, formatTime, pctColor } from '../utils/format'

export default function MarketTable({ coins, currency, rate }) {
  const convert = (usd) =>
    currency === 'USD' ? usd : usd == null || !rate ? null : usd * rate
  const headers = ['Rank', 'Coin', 'Price (USD)', 'Price (INR)', 'Market cap',
    'Volume (24h)', '24h', '7d', 'Updated']

  return (
    <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900">
      <table className="w-full whitespace-nowrap text-sm tabular-nums">
        <thead className="text-slate-400">
          <tr className="border-b border-slate-800">
            {headers.map((h) => <th key={h} className="px-4 py-3 text-left font-medium">{h}</th>)}
          </tr>
        </thead>
        <tbody>
          {coins.map((c) => (
            <tr key={c.coin_id} className="border-b border-slate-800/60 hover:bg-slate-800/40">
              <td className="px-4 py-3">{c.market_cap_rank ?? '—'}</td>
              <td className="px-4 py-3">
                <div className="flex items-center gap-2">
                  {c.image_url && <img src={c.image_url} alt="" className="h-6 w-6 rounded-full" />}
                  <span className="font-medium">{c.name}</span>
                  <span className="uppercase text-slate-500">{c.symbol}</span>
                </div>
              </td>
              <td className="px-4 py-3">{formatMoney(c.price_usd, 'USD')}</td>
              <td className="px-4 py-3">{formatMoney(c.price_inr, 'INR')}</td>
              <td className="px-4 py-3">{formatCompact(convert(c.market_cap_usd), currency)}</td>
              <td className="px-4 py-3">{formatCompact(convert(c.volume_usd), currency)}</td>
              <td className={`px-4 py-3 ${pctColor(c.change_24h_pct)}`}>{formatPct(c.change_24h_pct)}</td>
              <td className={`px-4 py-3 ${pctColor(c.change_7d_pct)}`}>{formatPct(c.change_7d_pct)}</td>
              <td className="px-4 py-3 text-slate-500">{formatTime(c.source_updated_at)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}