import { api } from '../api'
import type { Alert } from '../types'

interface Props {
  alerts: Alert[]
  onAcknowledge: (id: number) => void
}

export default function AlertsPanel({ alerts, onAcknowledge }: Props) {
  if (alerts.length === 0) {
    return (
      <div className="panel">
        <h2>Alerts</h2>
        <p className="muted">No active alerts. All sensors are within range.</p>
      </div>
    )
  }
  return (
    <div className="panel">
      <h2>Active alerts ({alerts.length})</h2>
      <ul className="alerts">
        {alerts.map((alert) => (
          <li key={alert.id} className={`alert ${alert.level}`}>
            <span className="badge">{alert.level}</span>
            <span className="alert-message">{alert.message}</span>
            <span className="alert-time">
              {new Date(alert.created_at).toLocaleString()}
            </span>
            <button
              onClick={() => {
                void api
                  .acknowledgeAlert(alert.id)
                  .then(() => onAcknowledge(alert.id))
              }}
            >
              Acknowledge
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}
