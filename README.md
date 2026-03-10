# Stealth Browser Framework

Stealth Browser Framework provides a profile-driven automation layer for browser sessions with pluggable backends, pooled sessions, and runtime inspection endpoints. It is built for teams that need a reusable automation control plane instead of one-off Playwright scripts.

## Problem Statement
Browser automation code often hardcodes fingerprint settings, proxy choices, and action flows inside individual scripts. That creates brittle behavior and makes it hard to reuse profiles across tasks. This repository solves that by separating browser profiles, backend transport, and session orchestration into one service that can run in deterministic mock mode locally or use a Playwright-backed transport when enabled.

## Architecture
See [`docs/diagrams/architecture.mmd`](docs/diagrams/architecture.mmd).

## Key Design Decisions
- Session orchestration is separated from browser transport so mock and Playwright backends share the same API contract.
- Fingerprint profiles live in YAML so automation behavior can change without editing code.
- The pool enforces bounded concurrency and explicit checkout state instead of spawning unbounded browser sessions.
- The framework persists recent sessions in memory so operators can inspect actions and status over HTTP.
- Graceful shutdown closes the active backend and prevents new sessions before process exit.

## Tech Stack
- Python `3.12`
- FastAPI `0.115.12`
- Pydantic `2.11.1`
- pluggable Playwright-compatible backend transport
- pytest `8.3.5`

## How It Works
At startup the framework loads browser profiles and selects a backend transport. The default mock backend simulates a browser for reliable local runs, while the Playwright backend can be enabled with configuration. `POST /sessions` checks a session out of the pool, applies the selected profile, and records actions such as navigation or content capture. Operators can inspect profiles, active sessions, and readiness through the HTTP API.

## Scalability Model
The first bottleneck is the configured pool size because each active session reserves browser capacity. Horizontal scaling is straightforward because session state is in memory and short-lived. At larger scale the same pool logic should sit behind a coordinator or queue to distribute workloads across nodes.

## Running Locally
```bash
docker compose up --build
docker compose run --rm api python -m pytest tests -q -o asyncio_default_fixture_loop_scope=function
```

## Configuration
- `APP_NAME`: service label returned by health endpoints.
- `APP_HOST`: bind host for non-container runs.
- `APP_PORT`: bind port for the API.
- `LOG_LEVEL`: request logging verbosity.
- `BACKEND_TYPE`: `mock` or `playwright` transport backend.
- `PROFILE_CONFIG_PATH`: YAML path for browser profiles.
- `POOL_SIZE`: maximum concurrent sessions.

## API Reference or CLI Usage
Create a session:

```bash
curl -X POST http://localhost:8080/sessions \
  -H "Content-Type: application/json" \
  -d '{"profile_id":"market-intel","start_url":"https://example.test/dashboard"}'
```

Execute an action:

```bash
curl -X POST http://localhost:8080/sessions/session_0001/actions \
  -H "Content-Type: application/json" \
  -d '{"action":"capture_text"}'
```

## Tests
```bash
docker compose run --rm api python -m pytest tests -q -o asyncio_default_fixture_loop_scope=function
```

The suite covers profile loading, pooled session behavior, and API session flows.

## License
MIT
