# Platform roadmap

Atlas is deliberately built as an extensible platform rather than a finished brokerage. The current milestone proves the core event-driven trading loop with paper execution.

## Implemented platform core

- Normalized simulated market-data ingestion, durable history, and WebSocket fan-out
- Order validation, idempotent submission, explicit lifecycle, and fills at simulated market prices
- Limit orders that rest until the market reaches them
- Transactional execution outbox and replay-safe consumer inboxes
- Fill ledger, long/short average-cost accounting, and position projections
- Moving-average strategies that share signal logic with their backtests and send idempotent orders
- Operator dashboard, metrics, containers, CI, container publishing, Kubernetes, and runbooks

## Next production-depth milestones

1. Real market-data adapter with reconnect, sequence-gap detection, backfill, and entitlements
2. Authentication, account authorization, audit actors, and API rate limits
3. Dedicated pre-trade risk service for exposure, concentration, and kill-switch controls
4. Exchange calendar, corporate actions, cash ledger, reconciliation, and mark-to-market P&L
5. Broker adapter behind the execution port while retaining paper execution for tests
6. OpenTelemetry traces, alert rules, consumer-lag dashboards, and failure-injection tests
7. Historical data service and distributed research/backtest jobs

## Optional applications

A notification service, analytics warehouse, or blockchain indexer should become a separate repository only when its data ownership and workload justify an independent deployable. Repository count is not the goal; credible boundaries are.
