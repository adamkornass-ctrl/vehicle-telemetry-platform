# Vehicle Telemetry Platform

![CI](https://github.com/adamkornass-ctrl/vehicle-telemetry-platform/actions/workflows/ci.yml/badge.svg)

Small FastAPI service that receives simulated vehicle telemetry, validates it and
returns the latest reading per vehicle. Learning project: the goal is to build a
complete delivery pipeline around it (tests, CI/CD, Docker, Kubernetes, monitoring).

## Architecture

    simulator -> FastAPI (uvicorn) -> in-memory store

## Run locally

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

Interactive docs: http://localhost:8000/docs

## Development

    pip install -r requirements-dev.txt   # runtime + test + tooling (Playwright, Locust)
    pytest

## Simulator

    python scripts/simulator.py --vehicles 3 --interval 2

## API

| Method | Path | Description |
| --- | --- | --- |
| GET | /health | Liveness check |
| POST | /telemetry | Store a reading (201, or 422 for invalid data) |
| GET | /vehicles | List known VINs |
| GET | /vehicles/{vin}/latest | Latest reading (404 if unknown) |

## Roadmap

Tests (pytest, Playwright), CI (GitHub Actions, TeamCity), Docker, Kubernetes,
Terraform, monitoring (Prometheus, Grafana), LLM-based test failure analysis.

## Tests

    pytest                                   # unit and API tests (no server needed)
    pytest --cov=app --cov-report=term-missing
    pytest e2e -v                            # end-to-end tests (server must be running)
    locust -f loadtests/locustfile.py --headless -u 20 -r 5 -t 30s --host http://127.0.0.1:8000

