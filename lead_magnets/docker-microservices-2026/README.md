# AI-Powered Smart Store — Docker & Microservices (2026 Production Playbook)

Official companion repository for the 7-episode YouTube series on **Under The Hood Dev** (`@underthehooddev_io`):
**Docker & Microservices: The 2026 Production Playbook (.NET 8 + React)**

## Architecture

```text
Browser (:8080)
   │
   ▼
┌──────────────────────────────┐
│   Nginx API Gateway (:8080)  │  ← Single origin, zero CORS headaches
└───────┬──────┬──────┬────────┘
        │      │      │
        ▼      ▼      ▼
  ┌─────────┐ ┌──────────────────┐ ┌───────────────────────────┐
  │ React   │ │ C# .NET 8 APIs   │ │ Python FastAPI AI Service │
  │ Vite TS │ │ • Product (:5001)│ │ • Cart Recommender (:8000)│
  │ (:5173) │ │ • User    (:5002)│ │ • Zero-key local fallback │
  └─────────┘ └────────┬─────────┘ └───────────────────────────┘
                       │ Internal Docker DNS (smartstore-net)
                       ▼
              ┌─────────────────┐       ┌──────────────────────────┐
              │ PostgreSQL 16   │       │ Prometheus (:9090) +     │
              │ (:5432, Volume) │       │ Grafana (:3000)          │
              └─────────────────┘       └──────────────────────────┘
```

## Quick Start (Local Development with Hot-Reloading)

```bash
cp .env.example .env
docker compose up --build
```

- **App (via Nginx Gateway):** `http://localhost:8080`
- **Products API:** `http://localhost:8080/api/products`
- **Users API:** `http://localhost:8080/api/users`
- **AI Recommender:** `http://localhost:8080/api/ai/recommend`
- **Prometheus:** `http://localhost:9090` (start with `docker compose --profile observability up`)
- **Grafana:** `http://localhost:3000` (`admin` / `admin`)

## Production Multi-Stage Build (~50MB Chiseled / Alpine Images)

```bash
docker compose -f docker-compose.prod.yml up --build -d
```

## Episode Map
- **EP 1:** Architecture & Domain-Driven Design (`README.md`, bounded contexts)
- **EP 2:** Local Dev Hot-Reloading (`Dockerfile.dev` + Bind Mounts)
- **EP 3:** Docker Compose, PostgreSQL & Internal DNS (`docker-compose.yml`, `db/init.sql`)
- **EP 4:** Python FastAPI AI Recommendation Microservice (`services/ai-recommender/`)
- **EP 5:** Nginx API Gateway & Zero CORS (`gateway/nginx.conf`, `frontend/vite.config.ts`)
- **EP 6:** Multi-Stage Production Builds (`Dockerfile.prod`, 1.5GB → ~50MB)
- **EP 7:** Prometheus & Grafana Observability (`observability/`)
