import type { ProductionLine } from '../types'

export default function ProductionPanel({ lines }: { lines: ProductionLine[] }) {
  return (
    <div className="panel">
      <h2>Production today</h2>
      {lines.map((line) => {
        const pct =
          line.target_today > 0
            ? Math.min(100, Math.round((line.produced_today / line.target_today) * 100))
            : 0
        return (
          <div key={line.id} className="production-row">
            <div className="production-label">
              <strong>{line.name}</strong>
              <span>
                {line.produced_today} / {line.target_today} units ({pct}%)
              </span>
            </div>
            <div className="progress">
              <div className="progress-bar" style={{ width: `${pct}%` }} />
            </div>
          </div>
        )
      })}
    </div>
  )
}
