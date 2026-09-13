# ADR 0003: Decimal values, UTC timestamps, and immutable identifiers

Status: Accepted

## Decision

Represent quantities and prices as decimal strings at service boundaries and fixed-precision numerics in PostgreSQL. All timestamps are timezone-aware UTC. Events and orders receive immutable UUIDs at creation, while caller-supplied client order IDs provide command idempotency.

## Consequences

Cross-language clients avoid binary floating-point surprises. Events remain correlatable through logs, streams, and databases. Clients must treat numeric JSON fields as strings and preserve identifiers across retries.
