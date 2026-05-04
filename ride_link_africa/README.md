# Ride Link Africa MVP

This repository now contains a production-oriented MVP backend for a single mobile app with rider/driver roles.

## Implemented
- FastAPI backend with JWT auth and role-aware flows.
- Endpoints: `/auth/register`, `/auth/login`, `/rides/request`, `/rides/accept`, `/rides/update`, `/drivers/nearby`, `/ai/journey-analysis/{ride_id}`, `/locations/history`.
- PostgreSQL-ready SQLAlchemy models for users, rides, location history, and AI journey insights.
- WebSocket endpoint `/ws/tracking/{ride_id}` for live tracking updates.
- Simulated payment completion when ride status becomes `completed`.
- Docker + docker-compose for backend and PostgreSQL.
- Minimal admin panel scaffold.

## Run
```bash
cd ride_link_africa
docker compose up --build
```

Backend: `http://localhost:8000` and docs at `http://localhost:8000/docs`.

## Mobile app
Use a single Flutter app with role-based navigation (Rider dashboard vs Driver dashboard) by reading `role` from `/auth/login` token response.
