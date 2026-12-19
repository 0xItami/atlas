# System architecture

## Boundary rationale

Market ingestion, order execution, portfolio accounting, and strategy evaluation have different
throughput, correctness, and release profiles. Keeping them separate makes those constraints
visible. The dashboard is a client, never a source of financial truth.

## Consistency model

- PostgreSQL transactions protect each service's local invariants.
- Execution writes orders and outgoing events to the same database transaction.
- An outbox relay publishes committed events to Redis Streams and records publication.
- Portfolio inserts an inbox marker and applies a fill in one transaction.
- Cross-service state is eventually consistent and observable through event lag.
- Portfolio and strategy results depend on event order, so each runs a single worker that never skips
  an event it failed to process.

## Failure behavior

| Failure | Behavior | Recovery |
|---|---|---|
| Market provider disconnect | No new events; history stays readable | Adapter reconnects and performs gap recovery |
| Market worker dies | Stream entries remain pending | Another consumer reclaims stale entries |
| Execution worker dies | Commands remain pending; orders stay open in PostgreSQL | A worker reclaims the commands and matches every open order |
| Order is cancelled before its command runs | The cancelled order is skipped under its row lock | None needed |
| Execution API dies after commit | Order and outbox remain durable | Relay publishes the committed outbox row |
| Duplicate execution event | Consumer sees existing inbox ID | Transaction becomes a no-op |
| Portfolio unavailable | Execution continues; event backlog grows | Unacknowledged fills are retried first, then the backlog, in stream order |
| Execution unavailable | The strategy worker stops at the event it cannot act on | It retries that event with the same idempotency key |
| Malformed event | Market, execution, and portfolio workers dead-letter it; strategy ignores it | An operator inspects the dead-letter stream |
| No current price for a symbol | Market orders are rejected; limit orders rest | Resting orders fill when the market reaches them |
| Dashboard unavailable | Backend processing continues | Client reconnects and reloads current projections |

## Trust boundaries

The local environment has no authentication and uses development credentials. A public deployment
must add identity, account authorization, symbol entitlements, TLS, request quotas, managed secrets,
and private database networking before accepting untrusted traffic.

