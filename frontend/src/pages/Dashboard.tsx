import { useCallback, useEffect, useState } from 'react'
import { api } from '../api'
import AlertsPanel from '../components/AlertsPanel'
import EnergyChart, { type SeriesPoint } from '../components/EnergyChart'
import ProductionPanel from '../components/ProductionPanel'
import type { Alert, Line, Sensor, Summary } from '../types'

export default function Dashboard() {
  const [summary, setSummary] = useState<Summary | null>(null)
  const [lines, setLines] = useState<Line[]>([])
  const [sensors, setSensors] = useState<Sensor[]>([])
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [series, setSeries] = useState<SeriesPoint[]>([])
  const [error, setError] = useState<string | null>(null)

  const load = useCallback(async () => {
    try {
      const [summaryData, lineData, sensorData, alertData] = await Promise.all([
        api.getSummary(),
        api.getLines(),
        api.getSensors(),
        api.getAlerts(true),
      ])
      setSummary(summaryData)
      setLines(lineData)
      setSensors(sensorData)
      setAlerts(alertData)
      setError(null)

      const byLine = await Promise.all(
        lineData.map((line) => api.getLineEnergy(line.id, 24)),
      )
      const merged = new Map<string, SeriesPoint>()
      byLine.forEach((points, i) => {
        points.forEach((point) => {
          // "MM-DD HH" label, unique per hour over the 24h window.
          const label = point.timestamp.slice(5, 13).replace('T', ' ')
          const row = merged.get(label) ?? { time: label }
          row[lineData[i].name] = point.energy_kwh
          merged.set(label, row)
        })
      })
      setSeries([...merged.values()])
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load dashboard data')
    }
  }, [])

  useEffect(() => {
    void load()
    const id = setInterval(() => {
      void load()
    }, 30000)
    return () => clearInterval(id)
  }, [load])

  const lineName = (id: number) => lines.find((l) => l.id === id)?.name ?? `#${id}`

  return (
    <div className="dashboard">
      <header>
        <h1>Energy Telemetry Dashboard</h1>
        <p className="muted">
          Industrial energy &amp; telemetry monitoring — all data simulated.
        </p>
      </header>

      {error && <div className="error">Could not reach the API: {error}</div>}

      {summary && (
        <section className="kpis">
          <div className="kpi">
            <span className="kpi-value">{summary.energy_today_kwh} kWh</span>
            <span className="kpi-label">Energy today</span>
          </div>
          <div className="kpi">
            <span className="kpi-value">{summary.active_alerts}</span>
            <span className="kpi-label">Active alerts</span>
          </div>
          <div className="kpi">
            <span className="kpi-value">{summary.lines}</span>
            <span className="kpi-label">Production lines</span>
          </div>
          <div className="kpi">
            <span className="kpi-value">{summary.sensors}</span>
            <span className="kpi-label">Sensors</span>
          </div>
        </section>
      )}

      <section className="panel">
        <h2>Energy consumption by line (last 24h)</h2>
        {series.length > 0 ? (
          <EnergyChart data={series} lineNames={lines.map((l) => l.name)} />
        ) : (
          <p className="muted">No energy data yet. Run the seed command on the backend.</p>
        )}
      </section>

      <section className="grid">
        {summary && <ProductionPanel lines={summary.production} />}
        <AlertsPanel
          alerts={alerts}
          onAcknowledge={(id) => setAlerts((a) => a.filter((x) => x.id !== id))}
        />
      </section>

      <section className="panel">
        <h2>Sensors</h2>
        <table>
          <thead>
            <tr>
              <th>Sensor</th>
              <th>Line</th>
              <th>Kind</th>
              <th>Latest</th>
              <th>Range</th>
            </tr>
          </thead>
          <tbody>
            {sensors.map((sensor) => (
              <tr key={sensor.id}>
                <td>{sensor.name}</td>
                <td>{lineName(sensor.line)}</td>
                <td>{sensor.kind}</td>
                <td>
                  {sensor.latest_value !== null
                    ? `${sensor.latest_value} ${sensor.unit}`
                    : '—'}
                </td>
                <td>
                  {sensor.threshold_min ?? '—'} – {sensor.threshold_max ?? '—'}{' '}
                  {sensor.unit}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  )
}
