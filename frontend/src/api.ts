import type { Alert, EnergyPoint, Line, Plant, Sensor, Summary } from './types'

const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api'

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`)
  if (!res.ok) throw new Error(`API request failed: ${res.status} ${path}`)
  return res.json() as Promise<T>
}

async function post<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, { method: 'POST' })
  if (!res.ok) throw new Error(`API request failed: ${res.status} ${path}`)
  return res.json() as Promise<T>
}

interface Paginated<T> {
  results: T[]
}

export const api = {
  getSummary: () => get<Summary>('/summary/'),
  getPlants: () => get<Paginated<Plant>>('/plants/').then((d) => d.results),
  getLines: () => get<Paginated<Line>>('/lines/').then((d) => d.results),
  getSensors: () => get<Paginated<Sensor>>('/sensors/').then((d) => d.results),
  getAlerts: (active = true) =>
    get<Paginated<Alert>>(`/alerts/?active=${active ? 'true' : 'false'}`).then(
      (d) => d.results,
    ),
  acknowledgeAlert: (id: number) => post<Alert>(`/alerts/${id}/acknowledge/`),
  getLineEnergy: (lineId: number, hours = 24) =>
    get<EnergyPoint[]>(`/lines/${lineId}/energy/?hours=${hours}`),
}
