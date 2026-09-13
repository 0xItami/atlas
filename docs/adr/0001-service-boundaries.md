# ADR 0001: Split Atlas by data ownership and change cadence

Status: Accepted

## Context

Market ingestion, order execution, portfolio accounting, strategy evaluation, and operator UI have different workloads, failure modes, and reasons to change. Keeping them in one deployable would hide the distributed-systems questions this project is designed to demonstrate.

## Decision

Use one repository and deployable per bounded capability. Each stateful service owns a PostgreSQL database. Services exchange commands through HTTP and immutable facts through Redis Streams. The umbrella repository contains only contracts, architecture, and local composition.

## Consequences

Services can be tested and deployed independently. Failures are isolated and event consumers can replay. The cost is explicit schema evolution, eventual consistency, more operational surface, and the need for idempotency at every event boundary.
