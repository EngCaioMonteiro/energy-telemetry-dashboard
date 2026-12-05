# Energy Telemetry Dashboard

[![CI](https://github.com/EngCaioMonteiro/energy-telemetry-dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/EngCaioMonteiro/energy-telemetry-dashboard/actions/workflows/ci.yml)

A full-stack dashboard for **industrial energy and telemetry monitoring**, inspired by real work on industrial process-optimization and energy-management platforms. It tracks energy consumption, production output and sensor health across plants and production lines, and raises alerts when a reading leaves its configured range.

> **All data is simulated.** The demo plant, lines, products and readings are fictional and generated locally. Nothing in this repository comes from any employer or client.

## Features

- **Plants, lines, sensors and readings** — full CRUD through a Django REST Framework API.
- **Energy charts** — hourly energy consumption (kWh) per production line over the last 24 hours.
- **Threshold alerts** — readings outside a sensor's configured range automatically raise warning/critical alerts, which can be acknowledged from the dashboard.
- **Production tracking** — units produced today vs. the target for each line.
- **Simulated telemetry generator** — a management command that creates realistic readings with a daily production pattern (ramp-up, peak hours, night slowdown).
- **Live dashboard** — React + TypeScript frontend that refreshes every 30 seconds.
- **CI** — GitHub Actions runs the backend test suite and the frontend build on every push and pull request.

## Tech stack

| Layer | Technology |
| --- | --- |
| Backend | Python 3.12, Django 5.1, Django REST Framework |
| Frontend | React 18, TypeScript, Vite, Recharts |
| Database | PostgreSQL 16 (Docker) / SQLite (local dev) |
| Infra | Docker Compose, GitHub Actions |

## Architecture

```
┌────────────────┐      REST / JSON      ┌──────────────────────────┐
│  React + TS    │ ───────────────────▶  │  Django + DRF            │
│  (Vite, :5173) │                       │  plants / lines / sensors│
│  Recharts      │ ◀───────────────────  │  readings / alerts       │
└────────────────┘                       │  summary, energy series  │
                                         └──────────┬───────────────┘
                                                    │ SQL
                                         ┌──────────▼───────────────┐
                                         │  PostgreSQL / SQLite     │
                                         └──────────────────────────┘
```

Key backend pieces:

- `backend/telemetry/models.py` — `Plant`, `Line`, `Sensor`, `Reading`, `Alert`.
- `backend/telemetry/alerts.py` — threshold evaluation (`warning` / `critical`) and alert creation with one-alert-per-sensor-per-hour deduplication.
- `backend/telemetry/views.py` — viewsets plus `SummaryView` and `LineEnergyView`.
- `backend/telemetry/management/commands/seed_demo.py` — creates the fictional demo plant.
- `backend/telemetry/management/commands/generate_readings.py` — generates simulated readings.

## Quick start (Docker Compose)

```bash
git clone https://github.com/EngCaioMonteiro/energy-telemetry-dashboard.git
cd energy-telemetry-dashboard
cp .env.example .env
docker compose up --build
```

Then seed the demo data (in another terminal):

```bash
docker compose exec backend python manage.py seed_demo
```

- Dashboard: http://localhost:5173
- API: http://localhost:8000/api/
- Django admin: http://localhost:8000/admin/ (create a superuser with `docker compose exec backend python manage.py createsuperuser`)

## Local development (without Docker)

Backend (SQLite by default):

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

The frontend reads the API base URL from `VITE_API_URL` (default `http://localhost:8000/api`, see `frontend/.env.example`).

To generate more readings at any time:

```bash
python manage.py generate_readings --hours 24 --interval-minutes 15
```

## API endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/health/` | Liveness probe |
| GET/POST | `/api/plants/` | List / create plants |
| GET/POST | `/api/lines/?plant=<id>` | List / create lines |
| GET/POST | `/api/sensors/?line=<id>` | List / create sensors |
| GET/POST | `/api/readings/?sensor=<id>&line=<id>&since=&until=` | List / create readings |
| GET | `/api/alerts/?active=true` | List alerts (active only with `active=true`) |
| POST | `/api/alerts/<id>/acknowledge/` | Acknowledge an alert |
| GET | `/api/summary/` | Energy today, active alerts, production vs target |
| GET | `/api/lines/<id>/energy/?hours=24` | Hourly energy series for a line |

Creating a reading above a sensor's threshold automatically creates an alert.

## Tests

```bash
cd backend
python manage.py test
```

The suite covers threshold evaluation, the main API endpoints (including automatic alert creation) and the demo seed command.

## Project structure

```
energy-telemetry-dashboard/
├── backend/                 # Django + DRF
│   ├── config/              # settings, urls, wsgi/asgi
│   └── telemetry/           # app: models, views, serializers, commands, tests
├── frontend/                # React + TypeScript (Vite)
│   └── src/
│       ├── api.ts           # typed API client
│       ├── components/      # EnergyChart, AlertsPanel, ProductionPanel
│       └── pages/           # Dashboard
├── docker-compose.yml       # postgres + backend + frontend
└── .github/workflows/ci.yml # backend tests + frontend build
```

## License

MIT — see [LICENSE](LICENSE).
