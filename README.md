# Atlas

Atlas is a multi-repository trading-systems portfolio: independent services cooperate through
explicit HTTP and event contracts while retaining separate data ownership, deployment, tests, and
operating boundaries.

This repository is the platform map and local composition root. Application code lives in sibling
repositories.

> Atlas is a paper-trading and engineering system. It does not provide investment advice or send
> orders to a live broker.

## Repositories

| Repository | Responsibility | Local port |
|---|---|---:|
| `atlas-market-data` | Provider ingestion, normalization, history, live WebSockets | 8011 |
| `atlas-execution` | Order management, risk checks, simulated execution, outbox relay | 8002 |
| `atlas-portfolio` | Positions, immutable fill ledger, realized and unrealized P&L | 8003 |
| `atlas-strategy-engine` | Strategy lifecycle, market-event consumption, backtesting | 8004 |
| `atlas-web` | Operator and trader dashboard | 3000 |
| `atlas-infrastructure` | Kubernetes and observability assets | — |

Each service can run alone. This repository's Compose file runs the platform as a system.

## Event flow

```mermaid
flowchart LR
    Provider --> MD[Market Data]
    MD -->|market events| Redis[(Redis Streams)]
    MD -->|live prices| WS[WebSocket API]
    Redis --> Strategy[Strategy Engine]
    Strategy -->|order request| Execution[Execution Service]
    User[Dashboard/User] -->|order request| Execution
    Execution -->|execution events| Redis
    Redis --> Portfolio[Portfolio Service]
    Portfolio -->|positions and P&L| Web[Atlas Web]
    WS --> Web
    Execution --> Web
```

## Run the complete platform

Place this repository beside all sibling Atlas repositories, then run:

```bash
cp .env.example .env
docker compose up --build
```

The PostgreSQL container creates one database per owning service. Redis carries durable event
streams; it is not a shared database. The dashboard is available at `http://localhost:3000`.

After the services are healthy, exercise the entire order-to-position path:

```bash
python scripts/smoke.py
```

## Contracts

Canonical JSON examples live in [`docs/event-contracts.md`](docs/event-contracts.md). Producers own
their schemas and must make backward-compatible additions. Consumers ignore unknown fields and
deduplicate by immutable event ID.

## Design principles

- A service owns its database; other services use APIs or events.
- Financial values cross boundaries as decimal strings, never binary floats.
- Commands request work; events state an immutable fact that already happened.
- Database writes and outgoing messages use transactional outboxes where consistency matters.
- Consumers keep inbox records so retries do not apply a financial effect twice.
- Live delivery may be lossy; durable recovery always has an explicit path.
- The local platform favors readability, while the boundaries permit independent scaling later.

See [`docs/system-architecture.md`](docs/system-architecture.md) for failure behavior and
[`docs/repository-strategy.md`](docs/repository-strategy.md) for why these boundaries are separate.
The current scope and next production milestones are explicit in [`docs/roadmap.md`](docs/roadmap.md).
