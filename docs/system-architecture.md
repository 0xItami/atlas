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

## Failure behavior

| Failure | Behavior | Recovery |
|---|---|---|
| Market provider disconnect | No new events; history stays readable | Adapter reconnects and performs gap recovery |
| Market worker dies | Stream entries remain pending | Another consumer reclaims stale entries |
| Execution API dies after commit | Order and outbox remain durable | Relay publishes the committed outbox row |
| Duplicate execution event | Consumer sees existing inbox ID | Transaction becomes a no-op |
| Portfolio unavailable | Execution continues; event backlog grows | Consumer catches up from its last acknowledgement |
| Dashboard unavailable | Backend processing continues | Client reconnects and reloads current projections |

## Trust boundaries

The local environment has no authentication and uses development credentials. A public deployment
must add identity, account authorization, symbol entitlements, TLS, request quotas, managed secrets,
and private database networking before accepting untrusted traffic.

