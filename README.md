# Atlas

[![CI](https://github.com/0xItami/atlas/actions/workflows/ci.yml/badge.svg)](https://github.com/0xItami/atlas/actions/workflows/ci.yml)

Atlas is an event-driven paper-trading platform built from small, independent services. A simulated
market feed drives a strategy engine, which places orders with an execution service. The resulting
fills update a portfolio ledger and a live dashboard.

The interesting part is what happens when something breaks. Orders and fills survive crashed
workers, database outages, and duplicated messages, and automated tests reproduce those failures
against real PostgreSQL and Redis.

> Atlas is a paper-trading and engineering system. Its market data is simulated. It does not provide
> investment advice or send orders to a live broker.

![Atlas dashboard running on simulated market data](docs/images/dashboard.jpg)

## Services

| Repository | What it does | Built with | Local port |
|---|---|---|---:|
| [`atlas-market-data`](https://github.com/0xItami/atlas-market-data) | Ingests trades and quotes, stores their history, and streams them live over WebSockets | Python, FastAPI, PostgreSQL, Redis | 8011 |
| [`atlas-execution`](https://github.com/0xItami/atlas-execution) | Accepts orders, applies risk limits, and fills them at the simulated market price | Python, FastAPI, PostgreSQL, Redis | 8002 |
| [`atlas-portfolio`](https://github.com/0xItami/atlas-portfolio) | Turns fills into an immutable ledger, positions, and realized P&L | Python, FastAPI, PostgreSQL, Redis | 8003 |
| [`atlas-strategy-engine`](https://github.com/0xItami/atlas-strategy-engine) | Runs moving-average strategies on live events and backtests them on supplied prices | Python, FastAPI, Redis | 8004 |
| [`atlas-web`](https://github.com/0xItami/atlas-web) | Read-only dashboard for positions, orders, prices, and strategies | TypeScript, Next.js, React | 3000 |
| [`atlas-infrastructure`](https://github.com/0xItami/atlas-infrastructure) | Kubernetes manifests, Prometheus, and Grafana | Kustomize, Docker | — |

This repository ties them together. It holds the architecture documents, the event contracts, the
Compose file that runs the whole platform, and an end-to-end smoke test. Each service also runs
alone.

## Event flow

```mermaid
flowchart LR
    Provider[Simulated feed] --> MD[Market Data]
    MD -->|market events| Redis[(Redis Streams)]
    Redis -->|prices| Strategy[Strategy Engine]
    Redis -->|prices| Execution[Execution Service]
    Strategy -->|order request| Execution
    Client[API client] -->|order request| Execution
    Execution -->|execution events| Redis
    Redis -->|fills| Portfolio[Portfolio Service]
    Portfolio -->|positions and P&L| Web[Atlas Web]
    MD -->|recent events| Web
    Execution -->|orders| Web
    Strategy -->|strategies| Web
```

## Run the complete platform

Requirements: Git and Docker with Compose. Clone every repository into the same folder:

```bash
for name in atlas atlas-market-data atlas-execution atlas-portfolio atlas-strategy-engine atlas-web; do
  git clone https://github.com/0xItami/$name.git
done
cd atlas
docker compose up --build
```

The PostgreSQL container creates one database per owning service. Redis carries durable event
streams; it is not a shared database. The dashboard is available at `http://localhost:3000`.

After the services are healthy, exercise the entire order-to-position path:

```bash
python scripts/smoke.py
```

Then start a strategy and watch its orders appear on the dashboard:

```bash
curl -X POST http://localhost:8004/v1/strategies \
  -H "Content-Type: application/json" \
  -d '{"name":"AAPL crossover","symbol":"AAPL","short_window":2,"long_window":3,"quantity":"1"}'
```

## Failure behaviour covered by tests

| Failure | Result |
|---|---|
| An order is cancelled while the execution worker is behind | Later orders still fill; the cancelled one does not |
| A worker dies after reading a message | The next worker finishes the work |
| The portfolio database goes down during a fill | The fill is retried first, so average cost and P&L stay correct |
| The same order or fill arrives twice | It takes effect once |
| A message is malformed | It does not block the messages behind it |

## Current limits

Market data is simulated, the strategy is a simple moving-average crossover, and there is no login
or account authorization, so the platform must not be exposed to the internet. P&L is realized only.
The Kubernetes manifests are rendered in CI but have not been run on a live cluster. The
[roadmap](docs/roadmap.md) lists what would come next.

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

Licensed under the MIT License.
