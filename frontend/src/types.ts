export interface Plant {
  id: number
  name: string
  location: string
  description: string
  created_at: string
}

export interface Line {
  id: number
  plant: number
  name: string
  product: string
  target_output_per_hour: number
  sensors_count: number
  created_at: string
}

export interface Sensor {
  id: number
  line: number
  name: string
  kind: 'energy' | 'power' | 'temperature' | 'vibration' | 'production'
  unit: string
  threshold_min: number | null
  threshold_max: number | null
  is_active: boolean
  latest_value: number | null
  created_at: string
}

export interface Reading {
  id: number
  sensor: number
  timestamp: string
  value: number
}

export interface Alert {
  id: number
  sensor: number
  reading: number | null
  level: 'warning' | 'critical'
  message: string
  acknowledged: boolean
  created_at: string
}

export interface ProductionLine {
  id: number
  name: string
  produced_today: number
  target_today: number
}

export interface Summary {
  energy_today_kwh: number
  active_alerts: number
  plants: number
  lines: number
  sensors: number
  production: ProductionLine[]
}

export interface EnergyPoint {
  timestamp: string
  energy_kwh: number
}
