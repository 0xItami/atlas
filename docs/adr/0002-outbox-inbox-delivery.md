# ADR 0002: Transactional outbox and idempotent inbox

Status: Accepted

## Context

Writing an order to PostgreSQL and publishing its event to Redis are separate operations. A crash between them can lose an event or publish it more than once.

## Decision

Execution writes the order and outbox event in one database transaction. A relay publishes committed outbox rows and marks them delivered. Portfolio records every consumed event ID in its inbox transaction before applying accounting changes.

## Consequences

Delivery is at least once, but financial effects are exactly once within each projection. Operators can inspect and retry undispatched outbox rows. Consumers must retain inbox identifiers for the required replay horizon.
