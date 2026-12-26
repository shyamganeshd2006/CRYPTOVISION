const LEVELS = [
  ['Too short', '#ef4444'], ['Weak', '#f97316'], ['Fair', '#facc15'],
  ['Good', '#22d3ee'], ['Strong', '#34d399'],
]

export default function PasswordStrength({ password }) {
  if (!password) return null
  const extras = [
    password.length >= 12,
    /[a-z]/.test(password) && /[A-Z]/.test(password),
    /\d/.test(password),
    /[^A-Za-z0-9]/.test(password),
  ].filter(Boolean).length
  const score = password.length < 8 ? 0 : Math.max(1, extras)
  const [label, color] = LEVELS[score]

  return (
    <div>
      <div className="h-1.5 rounded bg-slate-800">
        <div className="h-full rounded transition-all"
             style={{ width: `${(score + 1) * 20}%`, background: color, boxShadow: `0 0 10px ${color}` }} />
      </div>
      <p className="mt-1 text-xs" style={{ color }}>{label}</p>
    </div>
  )
}