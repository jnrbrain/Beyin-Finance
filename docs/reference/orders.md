---
description: Binance balance, order history, and take-profit and stop-loss orders on Spot.
---

# Balance and orders

Read your Binance balance, see your orders, and protect a coin you hold with a
take profit and a stop loss.

These operations need a [linked Binance account](../authentication.md#connect-binance).

```{page-operations}
```

:::{warning}
Placing and cancelling orders affects real money. Show the person the preview, and
wait for a clear yes before you place an order.
:::

## Get my Binance balance

```{operation} POST /user?request_type=binance_balance
:access: key
:permission: read
:summary: Returns the coins in your Spot, Futures, and Funding wallets.
```

```{request}
{}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "spot": {"BTC": 0.001, "USDT": 250.0},
    "spot_available": {"BTC": 0.001, "USDT": 200.0},
    "futures": {"USDT": 100.0},
    "funding": {"USDT": 50.0}
  }
}
```

- `spot` includes coins locked in open orders. `spot_available` contains only what
  you can use now.
- `unavailable_wallets`, when present, names the wallets that could not be read.
  Their empty lists mean "unknown", not "zero".
- `spot_available` is missing when the Spot wallet could not be read.

## List my orders

```{operation} POST /user?request_type=order_history
:access: key
:permission: read
:summary: Lists open or closed orders and positions, newest first.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `status` | string | No | `active` (default) for open orders and positions, `closed` for finished ones |
| `page_size` | integer | No | Items per page, 1 to 100. Default 25. |
| `last_evaluated_key` | string | No | Cursor from the previous page |

```{request}
{"status": "active"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "orders": [
      {
        "order_id": "ord_1784936800",
        "record_type": "oco_order",
        "order_history_id": "order#12345678",
        "timestamp": 1784936800,
        "strategy_name": "emacross",
        "coin": "BTC",
        "symbol": "BTCUSDT",
        "exchange_order_status": "NEW",
        "execution_mode": "real_trade",
        "order_source": "signal",
        "signal_position_key": "pos_1784850000",
        "oco_order_list_id": "12345678",
        "take_profit_price": "67000.00",
        "stop_loss_price": "63000.00"
      }
    ],
    "count": 1,
    "status": "active",
    "last_evaluated_key": "base64...",
    "has_more": true
  }
}
```

- The list covers orders that Beyin Finance tracks.
- The closed list also contains closed signals. A closed signal can appear even if
  no order was placed. Use `record_type` and `exchange_order_status` to tell them
  apart.
- To cancel an order, send its `order_history_id` and `symbol` to
  [Cancel an OCO order](#cancel-an-oco-order).

## Preview an OCO order

```{operation} POST /user?request_type=binance_order_preview
:access: key
:permission: read
:summary: Checks an order and returns the values Binance would accept. It places nothing.
```

An OCO order holds a take profit and a stop loss together. When one is filled,
Binance cancels the other. It sells a coin you already hold. It does not buy one.

The fields are the same as for [placing the order](#place-an-oco-order).
`idempotency_key` is not needed here.

```{request}
{
  "symbol": "BTCUSDT",
  "side": "BUY",
  "quantity": "0.001",
  "take_profit_price": "67000.00",
  "stop_loss_price": "63000.00",
  "order_source": "signal",
  "signal_position_key": "pos_1784850000"
}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "symbol": "BTCUSDT",
    "position_side": "BUY",
    "order_side": "SELL",
    "quantity": "0.001",
    "take_profit_price": "67000.00",
    "stop_loss_price": "63000.00",
    "price_precision": 2,
    "quantity_precision": 3,
    "minimum_notional": "5",
    "minimum_quantity": "0.00001",
    "maximum_quantity": "9000",
    "price_tick_size": "0.01",
    "quantity_step_size": "0.00001",
    "stop_loss_execution": "market",
    "balance_asset": "BTC",
    "available_balance": "0.010",
    "required_balance": "0.001",
    "balance_verified": true,
    "market_type": "spot",
    "leverage": 1,
    "order_source": "signal",
    "signal_position_key": "pos_1784850000",
    "irreversible": true
  }
}
```

- The API rounds the quantity and the prices to the steps that Binance allows. Show
  these returned values to the person, not the ones you sent.
- `position_side: "BUY"` means that you hold the coin. `order_side: "SELL"` means
  that the order sells it.
- `stop_loss_price` starts a market sale. The final price can be lower.
- A preview does not reserve the balance. The API checks everything again when you
  place the order.

## Place an OCO order

```{operation} POST /user?request_type=binance_order
:access: key
:permission: trade
:effect: Places a real order on Binance
:summary: Places a take profit and a stop loss for a coin you hold.
```

Before this call, get a successful [preview](#preview-an-oco-order) and a
clear yes from the person.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `symbol` | string | Yes | The pair, such as `BTCUSDT` |
| `side` | string | Yes | Always `BUY`: you hold the coin. `SELL` is not supported. |
| `quantity` | string | Yes | How much of the coin to sell |
| `take_profit_price` | string | Yes | Sell at this price for a gain |
| `stop_loss_price` | string | Yes | Start a market sale at this price. The final price is not guaranteed. |
| `order_source` | string | Yes | `signal` if the order belongs to one of your open signals, `independent` if not |
| `signal_position_key` | string | For `signal` | The `position_key` of the [open signal](signals.md#list-open-signals). Leave it out for `independent`. |
| `idempotency_key` | string | Yes | 16 to 128 letters, digits, `_`, or `-`. Use the same value when you repeat the order. |
| `entry_price` | string | No | Your purchase price, stored for reference |
| `market_type` | string | No | Only `spot`. `futures` returns `403`. |

Send prices and quantities as text, with the values from the preview.

```{request}
{
  "symbol": "BTCUSDT",
  "side": "BUY",
  "quantity": "0.001",
  "entry_price": "65000.00",
  "take_profit_price": "67000.00",
  "stop_loss_price": "63000.00",
  "market_type": "spot",
  "order_source": "signal",
  "signal_position_key": "pos_1784850000",
  "idempotency_key": "idem_1784990000"
}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "order_list_id": "12345678",
    "client_order_id": "exchange_client_order_id",
    "symbol": "BTCUSDT",
    "side": "SELL",
    "quantity": "0.00100",
    "take_profit_price": "67000.00",
    "stop_loss_price": "63000.00",
    "take_profit_order_type": "LIMIT_MAKER",
    "stop_loss_execution": "market",
    "orders": [
      {"symbol": "BTCUSDT", "orderId": 111, "type": "LIMIT_MAKER"},
      {"symbol": "BTCUSDT", "orderId": 222, "type": "STOP_LOSS"}
    ],
    "signal_position_key": "pos_1784850000",
    "order_source": "signal",
    "idempotency_key": "idem_1784990000",
    "status": "submitted"
  }
}
```

If you repeat a finished order with the same key, you get the stored answer with
`idempotent_replay: true`.

**When the outcome is not known yet**

The API can answer `202` with one of two states. In both cases the order may exist.

| `status` | Meaning |
|----------|---------|
| `processing` | The first request is still running |
| `unknown_checking` | Binance has not confirmed the result |

```json
{
  "ok": true,
  "data": {
    "status": "processing",
    "idempotency_key": "idem_1784990000",
    "message": "Order submission is being verified."
  }
}
```

Do not send a new order. Read the [order history](#list-my-orders), and use the
same key if you repeat the request.

**Errors**

- `400`: a field is not valid, the balance is too low, or the order breaks a
  minimum.
- `403`: Futures was requested, or the Binance key lacks a permission.
- `404`: the signal does not exist or is not open.
- `409`: the key was used for a different order, or the signal has another symbol.
- `422`: Binance refused the order.
- `429`: Binance limits the requests. Wait for `retry_after` if it is present.
- `503`: the API could not check the balance or the rules. No order was placed.

:::{dropdown} How the order looks on Binance
The take profit is a `LIMIT_MAKER` sell order. The stop loss is a `STOP_LOSS` order,
which sells at the market price after the trigger. Binance can refuse a take profit
that would fill at once. The Binance
[Spot API reference](https://developers.binance.com/en/docs/products/spot/rest-api)
describes the order types.
:::

## Cancel an OCO order

```{operation} POST /user?request_type=binance_order_cancel
:access: key
:permission: trade
:effect: Cancels a real order on Binance
:summary: Cancels an open take-profit and stop-loss order.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `symbol` | string | Yes | The pair, such as `BTCUSDT` |
| `order_history_id` | string | Yes | The ID from the [order history](#list-my-orders) |

```{request}
{"symbol": "BTCUSDT", "order_history_id": "order#12345678"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "status": "cancelled",
    "cancelled": true,
    "exchange_status": "ALL_DONE",
    "order_history_id": "order#12345678",
    "order_list_id": "12345678",
    "symbol": "BTCUSDT",
    "local_status_synced": true
  }
}
```

| `status` | Meaning |
|----------|---------|
| `cancelled` | The order is cancelled |
| `already_filled` | The take profit or the stop loss was filled first |
| `already_closed` | The order was closed before |
| `unknown_checking` | Not confirmed yet (`202`). Read the order history before you try again. |

**Errors**

- `404`: no open OCO order of yours has this ID.
- `409`: the record cannot be cancelled as a Spot OCO order.
