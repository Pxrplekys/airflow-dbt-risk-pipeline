# Bank/Insurance Risk Reporting Platform (FastAPI + Streamlit + Postgres)

A **self-service reporting** app for banking/insurance portfolio & risk:
- Postgres stores portfolio tables (clients, contracts, exposures)
- FastAPI exposes secure endpoints for KPIs + drilldowns
- Streamlit dashboard for risk/finance/compliance users
- Dockerized stack (enterprise-ready)

## Run (Docker)
```bash
cp .env.example .env
docker compose up --build
```

- API docs: http://localhost:8000/docs
- Dashboard: http://localhost:8501

Auth header for API: `x-api-key: dev-secret-key`
