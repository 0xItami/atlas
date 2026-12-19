# Event contracts

All timestamps are RFC 3339 UTC values. IDs are UUIDs. Decimal values are serialized as strings.

## Market event

Stream: `atlas:market-events`. Execution reads current prices from it, and strategy consumes trades.

```json
{
  "event_id": "7a77adba-0644-444b-b39f-e7bcd38aeea5",
  "event_type": "trade",
  "source": "simulated",
  "symbol": "AAPL",
  "sequence": 42,
  "occurred_at": "2026-09-13T12:00:00Z",
  "received_at": "2026-09-13T12:00:00.014Z",
  "price": "201.25",
  "size": "10"
}
```

## Order submitted

Stream: `atlas:order-commands`

```json
{
  "event_id": "3228c667-a867-452c-beae-6c93ff587c44",
  "event_type": "order.submitted",
  "occurred_at": "2026-09-13T12:01:00Z",
  "order_id": "4a7df0a4-ae64-4cdb-84bb-50ef3d1541b7",
  "account_id": "paper-default",
  "symbol": "AAPL",
  "side": "buy",
  "order_type": "limit",
  "quantity": "10",
  "limit_price": "201.00"
}
```

## Order filled

Stream: `atlas:execution-events`

```json
{
  "event_id": "b5042adf-5449-44ac-b6c4-d6f8c7af8939",
  "event_type": "order.filled",
  "occurred_at": "2026-09-13T12:01:00.250Z",
  "order_id": "4a7df0a4-ae64-4cdb-84bb-50ef3d1541b7",
  "account_id": "paper-default",
  "symbol": "AAPL",
  "side": "buy",
  "fill_quantity": "10",
  "fill_price": "200.95",
  "commission": "0"
}
```

The execution event ID is the portfolio service's inbox key. Replaying the same event cannot create
a second ledger entry.

## Dead-letter streams

An event that cannot be parsed moves to `<stream>:dead-letter` with `original_message_id`, `reason`,
and the original `event` payload.

