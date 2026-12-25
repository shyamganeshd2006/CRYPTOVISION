import { useState } from 'react'

const color = (v) =>
  v == null ? 'transparent' : `rgba(${v >= 0 ? '16,185,129' : '239,68,68'},${Math.abs(v) * 0.8})`

export default function CorrelationHeatmap({ data, names }) {
  const [picked, setPicked] = useState(null)
  const { coins, matrix } = data

  return (
    <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900 p-5">
      <h3 className="font-semibold">Correlation heatmap (Pearson, daily returns)</h3>
      <p className="my-2 text-sm text-slate-400">{picked ?? 'Click a cell for details.'}</p>
      <table className="text-xs tabular-nums">
        <thead>
          <tr><th />{coins.map((c) => <th key={c} className="p-1 font-medium text-slate-400">{names[c]}</th>)}</tr>
        </thead>
        <tbody>
          {coins.map((row, i) => (
            <tr key={row}>
              <th className="pr-2 text-right font-medium text-slate-400">{names[row]}</th>
              {coins.map((col, j) => (
                <td key={col} style={{ background: color(matrix[i][j]) }}
                    className="border border-slate-950">
                  <button className="h-9 w-16" onClick={() =>
                    setPicked(`${names[row]} vs ${names[col]}: ${matrix[i][j] ?? 'not enough data'}`)}>
                    {matrix[i][j]?.toFixed(2) ?? '—'}
                  </button>
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}