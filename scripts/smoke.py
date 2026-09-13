"""Exercise the complete local order-to-position flow using only the standard library."""

from __future__ import annotations

import json
import time
from typing import Any
from urllib.request import Request, urlopen
from uuid import uuid4


def request_json(
    url: str,
    *,
    method: str = "GET",
    body: dict[str, object] | None = None,
    headers: dict[str, str] | None = None,
) -> Any:
    payload = json.dumps(body).encode() if body is not None else None
    request = Request(url, data=payload, method=method, headers=headers or {})
    if payload is not None:
        request.add_header("Content-Type", "application/json")
    with urlopen(request, timeout=5) as response:  # noqa: S310 - fixed localhost endpoints
        return json.load(response)


def main() -> None:
    key = f"smoke-{uuid4()}"
    order = request_json(
        "http://localhost:8002/v1/orders",
        method="POST",
        headers={"Idempotency-Key": key},
        body={
            "account_id": "smoke-test",
            "symbol": "AAPL",
            "side": "buy",
            "order_type": "market",
            "quantity": "1",
        },
    )
    if order["status"] != "accepted":
        raise RuntimeError(f"order was not accepted: {order}")

    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        orders = request_json("http://localhost:8002/v1/accounts/smoke-test/orders")
        positions = request_json("http://localhost:8003/v1/accounts/smoke-test/positions")
        if orders and orders[0]["status"] == "filled" and positions:
            break
        time.sleep(0.5)
    else:
        raise RuntimeError("order did not reach the portfolio projection within 15 seconds")

    market = request_json("http://localhost:8011/v1/market-data/events?limit=1")
    if not market:
        raise RuntimeError("market-data stream has no persisted events")
    with urlopen("http://localhost:3000", timeout=5) as response:  # noqa: S310
        if response.status != 200:
            raise RuntimeError(f"dashboard returned HTTP {response.status}")

    print("Atlas smoke test passed: order accepted, filled, projected, and visible.")


if __name__ == "__main__":
    main()
