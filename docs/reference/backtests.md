---
description: Estimate, start, follow, cancel, list, and delete backtests.
---

# Run a backtest

A backtest tests a strategy on past prices. You start it, wait until it finishes,
and then [read the result](backtest-results.md).

[How a backtest works](../backtest-model.md) explains the rules behind the numbers.

```{page-operations}
```

## Choose how to run it

| | Chosen dates | Full history | Portfolio |
|---|---|---|---|
| Operation | [`run`](#run-on-chosen-dates) | [`full_range`](#run-on-full-history) | [`portfolio`](#run-a-portfolio) |
| Instruments | One | One or more | 2 to 50 |
| Period | The dates you send | All available data | The dates you send, or all data |
| Balance | One | One for each instrument | One shared by all |
| Can be published | No | Yes | Only with full history |

## Fields that all three share

The three launch operations and the estimate take these fields.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | The strategy to test |
| `symbol` | string | One of the two | One instrument, such as `BTCUSDT`, `EURUSD`, or `GOLD` |
| `symbols` | string[] | One of the two | Several instruments from the same market, such as `["BTCUSDT", "ETHUSDT"]` |
| `timeframe` | string | Yes | The candle length, such as `4h` |
| `max_hold_minutes` | integer | No | The longest time a position stays open, 1 to 43,200 minutes. Default 43,200 (30 days). |
| `exit_limits` | object | No | Limits for the distance of the exits. See [Limit the exits](#limit-the-exits). |
| `asset_class` | string | No | Send it only if a symbol exists in more than one market |
| `market` | string | No | The source of the candles. Send it only if a symbol exists in more than one market. |

- Send `symbol` or `symbols`, never both.
- Older requests with `coin`, `coins`, `max_hold_days`, or `max_wait_days` still
  work. Use the fields above in new programs.
- Some answers name the instrument `coin`, such as `BTC`.

## Estimate the cost

```{operation} POST /backtest?action=estimate
:access: key
:permission: read
:summary: Tells how much a backtest costs, how long it may take, and whether you can start it.
```

Send the [shared fields](#fields-that-all-three-share). Without dates, the estimate covers the
full history. Add `start_ts` and `end_ts` for chosen dates, and
`mode: "portfolio"` for a portfolio.

```{request}
{"strategy_name": "emacross", "symbol": "BTCUSDT", "timeframe": "4h"}
```

**Response**

```json
{
  "action": "estimate",
  "timeframe": "4h",
  "total_candles": 8334,
  "source_timeframe": "1m",
  "source_candles": 2000000,
  "estimated_cost_credits": 1.0,
  "credits_per_coin": 1.0,
  "billable_coins": 1,
  "commission_model": "binance_spot",
  "commission": 0.2,
  "estimated_duration_seconds": 69,
  "estimated_duration_human": "1 min 9 sec",
  "estimated_runtime_seconds_per_chunk": 69,
  "admission_estimated_runtime_seconds_per_chunk": 48,
  "runtime_budget_seconds": 840,
  "safe_runtime_seconds": 672,
  "within_runtime_budget": true,
  "estimated_source_rows_per_chunk": 200880,
  "warmup_source_rows_per_chunk": 7680,
  "lookahead_source_rows_per_chunk": 43200,
  "chunks": 14,
  "max_active_coins_per_user": 2,
  "current_credits": 7.35,
  "can_afford": true
}
```

| Name | Meaning |
|------|---------|
| `estimated_cost_credits` | The price. It equals the amount the launch takes. |
| `billable_coins` | How many instruments have usable data. Each costs 1 credit. |
| `current_credits` | The credits you can use for backtests now |
| `can_afford` | Whether they are enough |
| `within_runtime_budget` | Whether the test is small enough to run. If `false`, the launch returns `422`. |
| `estimated_duration_human` | The expected duration. It can be longer when the service is busy. |
| `total_candles` | Candles in your timeframe. `source_candles` counts the one-minute candles. |

`strategy.direction_warning` with the value `spot_long_entries_only` means that
the strategy also sells short, and that Spot leaves these entries out.

**Errors**

- `400`: only one of the two dates was sent, or the end is before the start.
- `400 spot_short_only`: the strategy only sells short. Choose Futures.
- `400 strategy_timeframe_mismatch`: use the first timeframe of the strategy.

:::{dropdown} The remaining numbers in the estimate
The service splits a long test into parts (`chunks`). For each part the answer
shows the one-minute rows it reads (`estimated_source_rows_per_chunk`), the rows
before the start that the strategy needs (`warmup_source_rows_per_chunk`), and the
rows after the end for open positions (`lookahead_source_rows_per_chunk`).

`estimated_runtime_seconds_per_chunk` is the expected time for one part.
`admission_estimated_runtime_seconds_per_chunk` is the value that the API compares
with `safe_runtime_seconds` to decide whether the test may start.
`coin_details`, when present, gives the numbers for each instrument.
`max_active_coins_per_user` is how many instruments run at the same time.
:::

## Get the available data of an instrument

```{operation} POST /backtest?action=info
:access: key
:permission: read
:summary: Shows from when to when price data exists for an instrument.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | The strategy you want to test |
| `symbol` | string | Yes | The instrument, such as `BTCUSDT` or `EURUSD` |
| `timeframe` | string | Yes | The candle length |
| `asset_class`, `market` | string | No | Send them only if the symbol exists in more than one market |

```{request}
{"strategy_name": "emacross", "symbol": "BTCUSDT", "timeframe": "4h"}
```

**Response**

```json
{
  "action": "info",
  "coin": "BTC",
  "symbol": "BTCUSDT",
  "instrument": {
    "asset_class": "crypto",
    "provider": "binance",
    "market": "spot",
    "exchange": "BINANCE",
    "symbol": "BTCUSDT"
  },
  "timeframe": "4h",
  "data_range": {
    "first_ts": 1514764800,
    "last_ts": 1784476800,
    "first_date": "2018-01-01",
    "last_date": "2026-07-19",
    "total_candles": 18730,
    "source_timeframe": "1m",
    "source_candles": 4495200
  },
  "strategy": {"slug": "emacross", "candle_count": 32},
  "cost_preview": {"credits_if_full": 1.0, "credits_per_coin": 1.0},
  "current_credits": 7.35
}
```

## List the timeframes of an instrument

```{operation} POST /backtest?action=list_timeframes
:access: key
:permission: read
:summary: Lists the timeframes you can use for an instrument.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `symbol` | string | Yes | The instrument, such as `EURUSD` |
| `asset_class`, `market` | string | No | Send them only if the symbol exists in more than one market |

```{request}
{"symbol": "EURUSD"}
```

**Response**

```json
{
  "action": "list_timeframes",
  "coin": "EURUSD",
  "symbol": "EURUSD",
  "instrument": {
    "asset_class": "forex",
    "provider": "dukascopy",
    "market": "forex",
    "exchange": "FX",
    "symbol": "EURUSD"
  },
  "timeframes": [
    {
      "timeframe": "1d",
      "suffix": "1DAY",
      "s3_key": "<opaque data key>"
    }
  ]
}
```

Use `timeframe`. The other values are internal and can change.

## Run on chosen dates

```{operation} POST /backtest?action=run
:access: key
:permission: credits
:cost: 1 credit, returned if it fails
:summary: Tests one instrument between two dates.
```

Send the [shared fields](#fields-that-all-three-share) with `symbol`, and these:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `start_ts` | number | Yes | Start, in Unix seconds |
| `end_ts` | number | Yes | End, in Unix seconds |
| `market_type` | string | No | `spot` (default) or `futures` |
| `leverage` | number | No | 1 to 125, only for Futures. Default 1. You can also change it later in the [result](backtest-results.md#try-other-settings). |
| `commission_model` | string | No | Set from the market. Crypto uses fixed commissions. See [Costs](../backtest-model.md#costs). |
| `commission` | number | No | Your own commission in percent, 0 to 0.3. Used only with `commission_model: "other"`. |
| `position_pct` | number | No | The share of the balance used for each trade, in percent. Default 100. |
| `min_gap_candles` | integer | No | The fewest candles between two entries. Default: one hour or one candle, whichever is longer. |
| `position_side` | string | No | `long` or `short`. Only for older strategies on Futures without a fixed direction. |

```{request}
:headers: Idempotency-Key: 5b0c7f0e-6a1d-4f7c-9c3e-1d2f3a4b5c6d

{
  "strategy_name": "emacross",
  "symbol": "BTCUSDT",
  "timeframe": "4h",
  "start_ts": 1735689600,
  "end_ts": 1767225600
}
```

**Response**

```json
{
  "action": "run",
  "mode": "async_chunked",
  "job_id": "1784936800_6a2326",
  "cost_credits": 1.0,
  "remaining_credits": 6.35,
  "chunks": 1,
  "status": "dispatched",
  "poll_actions": {
    "status": "?action=status&job_id=1784936800_6a2326",
    "result": "?action=result&job_id=1784936800_6a2326"
  }
}
```

Save `job_id`. You need it to follow the test and to read the result. A result
from chosen dates cannot be published in the Marketplace.

See [Errors at the start](#errors-at-the-start).

## Run on full history

```{operation} POST /backtest?action=full_range
:access: key
:permission: credits
:cost: 1 credit for each instrument, returned if it fails
:summary: Tests one or more instruments on all available data. Needed for publishing.
```

Send the [shared fields](#fields-that-all-three-share). Each instrument has its own balance and
its own result. You can also send `commission_model` and `commission`, as in
[Run on chosen dates](#run-on-chosen-dates).

```{request}
:headers: Idempotency-Key: 0c5a2b7e-93d4-4e1f-8b6a-7f8e9d0c1b2a

{
  "strategy_name": "emacross",
  "symbols": ["BTCUSDT", "ETHUSDT", "SOLUSDT"],
  "timeframe": "4h"
}
```

**Response**

```json
{
  "action": "full_range",
  "job_id": "1784936800_fr_abc",
  "coins": ["BTC", "ETH", "SOL"],
  "chunks": 3,
  "cost_credits": 3.0,
  "remaining_credits": 4.35,
  "status": "dispatched",
  "poll_actions": {
    "status": "?action=status&job_id=1784936800_fr_abc",
    "result": "?action=result&job_id=1784936800_fr_abc"
  }
}
```

See [Errors at the start](#errors-at-the-start).

## Run a portfolio

```{operation} POST /backtest?action=portfolio
:access: key
:permission: credits
:cost: 1 credit for each instrument, returned if it fails
:summary: Tests 2 to 50 instruments that share one balance.
```

The balance is divided into slots. Each position uses the current balance divided
by the number of slots. An instrument holds at most one position at a time. A
signal without a free slot is skipped and counted.

Send the [shared fields](#fields-that-all-three-share) with `symbols`, and these:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `divide` | integer | No | The number of slots. Default: the number of instruments, which is also the maximum, up to 20. |
| `initial_balance` | number | No | The starting balance. Default 100. |
| `start_ts`, `end_ts` | integer | No | The dates, in Unix seconds. Without them, the full history of each instrument is used. |
| `commission_model`, `commission` | string, number | No | As in [Run on chosen dates](#run-on-chosen-dates) |

```{request}
:headers: Idempotency-Key: 7d1e2f3a-4b5c-4d6e-9f80-a1b2c3d4e5f6

{
  "strategy_name": "emacross",
  "symbols": ["BTCUSDT", "ETHUSDT", "SOLUSDT"],
  "timeframe": "4h",
  "divide": 3,
  "initial_balance": 100
}
```

**Response**

```json
{
  "action": "portfolio",
  "job_id": "pf_1784936800_ab12cd",
  "coins": ["BTC", "ETH", "SOL"],
  "divide": 3,
  "initial_balance": 100,
  "chunks": 3,
  "cost_credits": 3.0,
  "remaining_credits": 4.35,
  "status": "dispatched",
  "poll_actions": {
    "status": "?action=status&job_id=pf_1784936800_ab12cd",
    "result": "?action=result&job_id=pf_1784936800_ab12cd"
  }
}
```

If you want an independent result for each instrument with chosen dates, start
`run` once for each. The result of a portfolio also contains the result of each
instrument. See [Get the result of one coin](backtest-results.md#get-the-result-of-one-coin).

## Errors at the start

These apply to `run`, `full_range`, and `portfolio`. Send an `Idempotency-Key`
header with each launch. If you repeat a request with the same key within 24 hours,
you get the first job, and the answer carries `Idempotent-Replayed: true`. Without
a key, a repeated launch can create a second job and charge again.

| Answer | Meaning | What to do |
|--------|---------|------------|
| `400 invalid_exit_limits` | The exit limits are not valid | See [Limit the exits](#limit-the-exits) |
| `402` | Not enough credits | Add credits |
| `409 idempotency_conflict` | The key was used with other fields | Use a new key for a new test |
| `422 backtest_runtime_limit` | The test is too large. No credit was taken. | Choose fewer dates, a shorter holding time, or a strategy that looks back less |
| `429 backtest_concurrency_limit` | Your account runs as many tests as it may | Wait for `Retry-After` |
| `429 backtest_capacity_exceeded` | The service is full | Wait for `Retry-After` |

:::{dropdown} Example answers
**Too many tests at the same time**

```json
{
  "error": "You already have the maximum number of backtests running. Wait for one to finish, then try again.",
  "reason": "backtest_concurrency_limit",
  "current_running": 2,
  "max_concurrent": 3,
  "retry_after": 15
}
```

**The test is too large**

```json
{
  "error": "This backtest is estimated to exceed the safe execution time: about 700 seconds per chunk against a 672-second budget. Reduce the strategy lookback or holding period, or select a timeframe/date range with a smaller M1 workload.",
  "code": "backtest_runtime_limit",
  "reason": "RUNTIME_LIMIT",
  "details": {
    "timeframe": "1d",
    "strategy_lookback_candles": 2000,
    "estimated_runtime_seconds": 700,
    "runtime_budget_seconds": 840,
    "safe_runtime_seconds": 672
  }
}
```
:::

## Limit the exits

`exit_limits` keeps the take profit and the stop loss within a range. The values
are distances from the entry price in percent, before leverage.

| Name | Range | Meaning |
|------|-------|---------|
| `min_tp_pct` | 0.01 to 500 | The nearest take profit |
| `max_tp_pct` | 0.01 to 500 | The farthest take profit |
| `min_sl_pct` | 0.01 to 100 | The nearest stop loss |
| `max_sl_pct` | 0.01 to 100 | The farthest stop loss |

This example asks for a take profit of at least 2.25% and a stop loss of at most
1.2%:

```json
{"exit_limits": {"min_tp_pct": 2.25, "max_sl_pct": 1.2}}
```

- Every value is optional. Use at most two decimal places.
- A minimum above its maximum, or a farthest take profit that cannot cover the
  costs, is refused before any charge.
- The test moves an exit to the nearest allowed price. If no price fits, it skips
  the signal.
- Send the same `exit_limits` to the estimate and to the launch.
- An empty object, `{}`, sets no limit except the one that covers the costs.
- A real stop can still fill at a worse price than the limit.

:::{dropdown} Older limit fields
Without `exit_limits`, the test uses these fields and defaults. Do not mix them with
`exit_limits`. The API answers `400 invalid_exit_limits`.

| Name | Default | Meaning |
|------|---------|---------|
| `min_profit_pct` | 0.01 | The least net gain at the take profit, after costs. The distance is at least the larger of 2 × commission and `min_profit_pct` + commission + spread. |
| `max_profit_pct` | 100 | The farthest take profit, up to 500 |
| `min_loss_pct` | 0.1 | The nearest stop loss |
| `max_loss_pct` | 50 | The farthest stop loss |
| `signal_filter_mode` | `clamp` | `clamp` moves an exit into the range. `reject` skips the signal instead. |

In both modes the test raises a take profit that does not cover the costs, and it
skips the signal if that is above `max_profit_pct`.
:::

## Check the status

```{operation} POST /backtest?action=status
:access: key
:permission: read
:summary: Shows whether a backtest is waiting, running, or finished.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `job_id` | string | Yes | The ID from the launch |

```{request}
{"job_id": "1784936800_6a2326"}
```

**Response**

```json
{
  "job_id": "...",
  "status": "running",
  "progress_pct": 65,
  "elapsed_seconds": 42,
  "estimated_remaining_seconds": 22,
  "coin_progress": {
    "BTC": {"status": "running", "progress_pct": 65},
    "ETH": {"status": "queued", "progress_pct": 0}
  },
  "active_coins": ["BTC"],
  "queued_coins": ["ETH"],
  "max_active_coins_per_user": 2
}
```

| `status` | Meaning |
|----------|---------|
| `queued` | Waiting to start |
| `running`, `scanning` | Working through the prices |
| `merging` | Saving the result |
| `completed` | Finished. Read the [result](backtest-results.md#get-the-result). |
| `failed` | Stopped by an error. `error` gives the reason, and `refunded` with `refunded_amount` shows the returned credits. |
| `cancelled` | Stopped by you |

At most two instruments of an account run at the same time. The others wait in
`queued_coins`. If any part of the data cannot be processed, the whole test fails
and the credits come back. You never get a partial result.

## Cancel a backtest

```{operation} POST /backtest?action=cancel
:access: key
:permission: write
:cost: Free. The credits come back
:effect: Stops a running test
:summary: Stops a backtest that has not finished.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `job_id` | string | Yes | The backtest to stop |

```{request}
{"job_id": "1784936800_6a2326"}
```

The test stays in your list as `cancelled`. A `409` means that the result is being
saved or is ready. Check the status again.

## List my backtests

```{operation} POST /user?request_type=backtest_history
:access: key
:permission: read
:summary: Lists your backtests with their main figures, newest first.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | No | Only this strategy |
| `coin` | string | No | Only this coin, such as `BTC` |
| `timeframe` | string | No | Only this timeframe, such as `4h` |
| `job_id` | string | No | Only this backtest, also if it is archived |
| `favorites_only` | boolean | No | Only favorites, archived ones included |
| `archived` | boolean | No | `true` for archived backtests only |
| `signal_bound_only` | boolean | No | Only backtests linked to your live signals or to a listing |
| `sort_by` | string | No | `created_at` (default), `total_return_pct`, or `avg_monthly_return_pct` |
| `sort_order` | string | No | `desc` (default) or `asc` |
| `page_size` | integer | No | Items per page, 1 to 100. Default 25. |
| `last_evaluated_key` | string | No | Cursor from the previous page |

```{request}
{"strategy_name": "emacross", "coin": "BTC", "timeframe": "4h"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "backtests": [
      {
        "job_id": "...",
        "strategy_name": "emacross",
        "coin": "BTC",
        "timeframe": "4h",
        "cost_credits": 1.0,
        "created_at": 1784936800,
        "summary": {
          "total_trades": 7,
          "win_rate": 71.43,
          "total_return_pct": 5.46
        }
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
| `avg_monthly_return_pct` | The steady monthly return that gives the same total. A month has 30.4375 days, and the period is at least one month. `null` when it cannot be calculated. |
| `archived`, `favorite` | Your own marks |
| `delete_protected`, `signal_linked` | The backtest belongs to a listing or to your live signals, so it cannot be deleted |
| `marketplace_publications` | The listings that use this backtest, with the settings at the time of publishing |
| `active_signal_bindings` | Your live signals that use this strategy |

Without `archived`, the list leaves out archived backtests. Backtests without a
value come last when you sort by a return.

## Delete a backtest

```{operation} POST /backtest?action=delete_backtest
:access: key
:permission: write
:effect: Deletes the backtest for good
:summary: Deletes a backtest and its result.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `job_id` | string | Yes | The backtest to delete |

```{request}
{"job_id": "1784936800_6a2326"}
```

**Response**

```json
{
  "action": "delete_backtest",
  "success": true,
  "job_id": "1784936800_6a2326",
  "deleted_objects": 6
}
```

Very old results without a `job_id` use `strategy_name` and `backtest_key` instead.

**Errors**

- `409 backtest_marketplace_linked`: a listing uses this backtest, even if the
  listing is closed.
- `409 backtest_signal_linked`: your live signals use this strategy. Remove them
  first.
- `409 backtest_links_unverified`: the API could not check the links. Nothing was
  deleted.
