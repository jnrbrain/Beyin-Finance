---
description: Open and closed signals, and the strategies that send them.
---

# Signals

A signal tells you that the rule of a strategy was met on live prices. It is not an
order. You receive signals from your own strategies and from listings you subscribe
to.

```{page-operations}
```

## List open signals

```{operation} POST /user?request_type=active_signals
:access: key
:permission: read
:summary: Lists the signals that are still open.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string or string[] | No | Only these strategies |
| `listing_id` | string | No | Only this Marketplace listing |
| `page_size` | integer | No | Items per page, 1 to 50. Default 25. |
| `last_evaluated_key` | string | No | Cursor from the previous page |

```{request}
{"strategy_name": ["emacross", "rsibounce"]}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "signals": [
      {
        "position_key": "emacross#BTC#1784850000",
        "coin": "BTC",
        "symbol": "BTCUSDT",
        "market_type": "spot",
        "timeframe": "4h",
        "leverage": "1",
        "order_id": "AUTO#49ef90a3b61d1a22",
        "strategy_name": "emacross",
        "owner": "<BEYIN_ID>",
        "side": "LONG",
        "signal_mode": "signal_orders",
        "entry_price": "67234.50",
        "limit_price": "69500.00",
        "stop_price": "65800.00",
        "source": "user",
        "created_at": 1784850000,
        "is_active": true,
        "entry_status": "",
        "last_entered_at": 0
      }
    ],
    "count": 1,
    "last_evaluated_key": "base64...",
    "has_more": true
  }
}
```

| Name | Meaning |
|------|---------|
| `position_key` | The ID of the signal. Use it for [details](#get-one-signal) and as `signal_position_key` in an [order](orders.md#place-an-oco-order). |
| `side` | `LONG` expects a rising price, `SHORT` a falling one |
| `entry_price`, `limit_price`, `stop_price` | Entry, take profit, and stop loss |
| `signal_mode` | `signal_only` means that the signal has no take profit or stop loss |
| `market_type` | `spot` or `futures` |
| `data_market` | The market the candles came from, if it is present |
| `entry_status`, `last_entered_at` | Whether you bought from this signal, and when |

- An empty list is normal while no rule is met. A page can also be empty while
  `has_more` is `true`. Keep reading.
- Show `public_name` for signals from the Marketplace. Two listings can have the
  same title, so filter by `listing_id`.
- To see real orders, read the [order history](orders.md#list-my-orders).
- Older signals can lack market details.

## List closed signals

```{operation} POST /user?request_type=signal_history
:access: key
:permission: read
:summary: Lists finished signals with their results.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `filters` | object | No | Any of `coin`, `strategy_name`, `listing_id`, and `owner` (the Beyin ID of the publisher) |
| `page_size` | number | No | Items per page, up to 50. Default 20. |
| `last_evaluated_key` | string | No | Cursor from the previous page |

```{request}
{"filters": {"coin": "BTC", "strategy_name": "emacross"}, "page_size": 20}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "signals": [
      {
        "closed_key": "...",
        "coin": "BTC",
        "strategy_name": "emacross",
        "side": "LONG",
        "signal_mode": "signal_orders",
        "entry_price": "67234.50",
        "limit_price": "69500.00",
        "stop_price": "65800.00",
        "exit_price": "69500.00",
        "result": "GAIN",
        "source": "user",
        "created_at": 1784850000,
        "closed_at": 1784950000
      }
    ],
    "count": 1,
    "last_evaluated_key": "base64...",
    "has_more": true
  }
}
```

`result` describes the strategy, not your account. An order may have ended
differently, or may not exist. The other fields match the open signals.

## Get one signal

```{operation} POST /user?request_type=signal_detail
:access: key
:permission: read
:summary: Returns one open or closed signal.
```

Send exactly one of the two fields.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `position_key` | string | One of the two | The ID from an open signal or a notification. It also works after the signal closes. |
| `closed_key` | string | One of the two | The ID from the list of closed signals |

```{request}
{"position_key": "emacross#BTC#1784850000000"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "signal": {
      "position_key": "emacross#BTC#1784850000000",
      "closed_key": "1784950000#emacross#BTC#1784850000000#AUTO#49ef90a3b61d1a22",
      "coin": "BTC",
      "symbol": "BTCUSDT",
      "market_type": "spot",
      "data_market": "spot",
      "timeframe": "4h",
      "leverage": "1",
      "order_id": "AUTO#49ef90a3b61d1a22",
      "strategy_name": "emacross",
      "owner": "<BEYIN_ID>",
      "side": "LONG",
      "signal_mode": "signal_orders",
      "entry_price": "67234.50",
      "limit_price": "69500.00",
      "stop_price": "65800.00",
      "exit_price": "69500.00",
      "result": "GAIN",
      "close_type": "TARGET",
      "source": "user",
      "created_at": 1784850000,
      "closed_at": 1784950000,
      "status": "closed",
      "is_active": false,
      "entry_status": "",
      "last_entered_at": 0
    }
  },
  "timestamp": 1784950001
}
```

`status` is `opened` or `closed`. A closed signal also has `closed_at`,
`exit_price`, `result`, and `close_type`.

**Errors**

- `400 validation_failed`: the ID is not valid.
- `404 signal_not_found`: the signal does not exist, is not yours, or is too old.
- `503 signal_detail_unavailable`: try again later.

## List strategies that send signals

```{operation} POST /user?request_type=signal_strategy_list
:access: key
:permission: read
:summary: Lists your strategies, listings, and subscriptions that can send signals.
```

```{request}
{}
```

The answer contains `active_count`, `published_count`, `license_valid`, `limit`, and
`strategies`. Each entry has:

| Name | Meaning |
|------|---------|
| `id`, `name`, `coins` | What it is, and which coins it follows |
| `source` | `own`: your strategy. `published`: your listing. `marketplace`: a subscription. |
| `paused`, `can_pause` | Whether it is paused, and whether you may pause it |
| `listing_id`, `owner`, `monthly_price_credits`, `auto_renew`, `expires_at` | Only for subscriptions |

- `limit` is the number of active strategies in your plan.
- Each published listing uses one of these places until you close it, and it cannot
  be paused.
- Signals from your own strategies cost nothing.

## Pause or resume signals

```{operation} POST /user?request_type=signal_strategy_set_paused
:access: key
:permission: write
:summary: Stops or restarts the signals of one strategy or subscription.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `source` | string | Yes | `own` or `marketplace`, from the list |
| `id` | string | Yes | The `id` from the list |
| `paused` | boolean | Yes | `true` to pause, `false` to resume |

```{request}
{"source": "marketplace", "id": "sub_5c9f...", "paused": true}
```

A paused entry frees its place in your plan. A paused subscription still renews and
still costs credits. To stop paying, [unsubscribe](marketplace.md#unsubscribe).

If your credits are too low for a renewal, you get a reminder within the three days
before it, and a notice if the subscription ends for this reason.

**Errors**

- `403 active_signal_strategy_limit`: your plan has no free place.
- `403 multi_timeframe_plan_required`: a strategy with several timeframes needs Pro
  or Investor.
- `409 published_strategy_unpausable`: close the listing instead.

## Preview a purchase from a signal

```{operation} POST /user?request_type=signal_entry_preview
:access: session
:effect: Reads data
:summary: Shows what a Spot purchase from an open signal would cost. It buys nothing.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `signal_position_key` | string | Yes | The open signal |
| `quote_amount_usdt` | number | Yes | How much USDT to spend |

```{request}
{"signal_position_key": "emacross#BTC#1784850000", "quote_amount_usdt": 50}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "signal_position_key": "emacross#BTC#1784850000",
    "symbol": "BTCUSDT",
    "market_type": "spot",
    "side": "BUY",
    "quote_amount_usdt": "50",
    "current_price": "67234.50",
    "estimated_quantity": "0.00074",
    "minimum_notional": "5",
    "available_usdt": "125.00",
    "required_usdt": "50.100",
    "estimated_fee_buffer_pct": "0.2",
    "order_type": "MARKET",
    "irreversible": true
  }
}
```

- Only long signals on Spot can be bought.
- The quantity is an estimate. The check adds 0.2% for the fee.

## Buy from a signal

```{operation} POST /user?request_type=signal_entry_submit
:access: session
:effect: Places a real order on Binance
:summary: Buys the coin of an open signal on Spot, after the person confirms.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `signal_position_key` | string | Yes | The open signal |
| `quote_amount_usdt` | number | Yes | How much USDT to spend |
| `idempotency_key` | string | Yes | 16 to 128 letters, digits, `_`, or `-`. Use the same value when you repeat the request. |

```{request}
{
  "signal_position_key": "emacross#BTC#1784850000",
  "quote_amount_usdt": 50,
  "idempotency_key": "entry_1784850100_5ab2f44c1bb34d2e"
}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "status": "submitted",
    "symbol": "BTCUSDT",
    "market_type": "spot",
    "side": "BUY",
    "order_type": "MARKET",
    "quote_amount_usdt": "50",
    "executed_quantity": "0.00074",
    "average_price": "67250.00",
    "binance_order_id": "123456789",
    "client_order_id": "BFENT_..."
  }
}
```

- The order buys at the market price. It does not add a take profit or a stop loss.
  Those are separate steps that the person confirms.
- Each signal can be bought once, in the app or in Telegram. A second purchase
  returns `409 signal_already_entered`.
- `202` with `unknown_checking` means that the result is not known yet. Check your
  Binance account, and keep the same key.
