export default function DataTable({ title, columns, rows }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900 p-5">
      <h3 className="mb-3 font-semibold">{title}</h3>
      <table className="w-full whitespace-nowrap text-sm tabular-nums">
        <thead className="text-slate-400">
          <tr>{columns.map(([label]) => <th key={label} className="px-3 py-2 text-left font-medium">{label}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.coin_id} className="border-t border-slate-800">
              {columns.map(([label, render]) => <td key={label} className="px-3 py-2">{render(row)}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}