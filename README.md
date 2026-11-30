---
title: Habook PDF Service
emoji: 📄
colorFrom: blue
colorTo: purple
sdk: docker
sdk_version: "0.5.13"
app_port: 7860
pinned: false
license: mit
---

# Habook PDF Service

Stateless PDF renderer built with FastAPI + WeasyPrint. Full Unicode and RTL support (Arabic, CJK, ...).

## Endpoints

| Method | Path       | Auth      | Description                    |
|--------|------------|-----------|--------------------------------|
| GET    | `/`        | None      | Service info                   |
| GET    | `/health`  | None      | Health check                   |
| POST   | `/render`  | Bearer*   | Render HTML → PDF              |

\* Auth is skipped when `WEASYPRINT_API_KEY` is unset.

## Render request

```json
POST /render
Content-Type: application/json
Authorization: Bearer <token>

{
  "html": "<html><body><h1>Hello</h1></body></html>",
  "page_size": "A5",
  "margin_mm": 20,
  "base_url": null
}
```

**Response:** `application/pdf` with `x-page-count` header.

## Environment

| Variable | Description |
|---|---|
| `WEASYPRINT_API_KEY` | Bearer token (optional, skips auth when unset) |
| `PORT` | Auto-set by Spaces to `7860` |

## Local test

```bash
docker build -t Habook .
docker run -p 7860:7860 -e WEASYPRINT_API_KEY=dev-key Habook
curl http://localhost:7860/health
```