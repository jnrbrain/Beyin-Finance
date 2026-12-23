---
description: Publish a tested strategy, change its title or price, follow its scans, and close it.
---

# Marketplace: publish

Offer a tested strategy to others. Subscribers receive its signals and pay the
monthly price you set. They never see the rule itself.

```{page-operations}
```

## What you need

1. A finished backtest on [full history](backtests.md#run-on-full-history),
   or a portfolio that covers all available data.
2. A positive total return.
3. At least one coin that has a positive return and at least 30 trades, and gains
   more than 0.1% per trade on average (geometric mean above 1.001).
4. The same strategy version as in the backtest. If you changed the strategy, test
   it again.
5. The position size mode `compound`, which is the default.
6. A Binance coin. Other markets have no live signals yet.
7. For a strategy with several timeframes, a Pro or Investor plan.

The API checks all of this itself. It does not trust figures sent by a program.

## Publish a listing

```{operation} POST /user?request_type=marketplace_publish
:access: key
:permission: write
:effect: Makes a listing visible to everyone
:summary: Publishes a strategy in the Marketplace.
```

Send an `Idempotency-Key` header. If you repeat the request with the same key within
24 hours, you get the first answer with `Idempotent-Replayed: true`.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_key` | string | Yes | The permanent `strategy_name` of your strategy. Subscribers do not see it. |
| `public_name` | string | Yes | The title that people see, 1 to 64 characters, on one line |
| `monthly_price_credits` | number | Yes | The price for 30 days: `0` for free, or 0.1 to 100 |
| `requested_coins` | string[] | Yes | The coins to offer. Coins that do not qualify are left out. |
| `backtest_job_id` | string | For `full` | The finished backtest |
| `backtest_saved_revision` | integer | No | The `saved_revision` of a saved portfolio. Leave it out, or send `0`, for the first result. |
| `description` | string | No | Up to 500 characters, without HTML |
| `signal_mode` | string | No | `full` (default): entry and exit, with a backtest. `signal_only`: entries only, without a backtest. |
| `divide` | integer | No | The number of slots. It must match the backtest, so you can leave it out. |

```{request}
:headers: Idempotency-Key: c2b7a1de-7f43-4b0e-9a65-3f1c0d9e8b72

{
  "strategy_key": "emacross",
  "public_name": "Trend Takip Edici",
  "description": "EMA crossover for BTC",
  "monthly_price_credits": 0,
  "signal_mode": "full",
  "backtest_job_id": "job-123",
  "backtest_saved_revision": 7,
  "requested_coins": ["BTC", "ETH"]
}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "listing_id": "lst_abc123",
    "public_name": "Trend Takip Edici",
    "strategy_name": "Trend Takip Edici",
    "status": "active",
    "listed_coins": ["BTC", "ETH"],
    "rejected_coins": {},
    "monthly_price_credits": 0,
    "billing_period": "monthly",
    "signal_mode": "full",
    "backtest_job_id": "job-123",
    "backtest_saved_revision": 7,
    "backtest_result_view": "saved_portfolio",
    "run_config": {
      "timeframe": "4h",
      "data_market": "spot",
      "market_type": "futures",
      "position_side": "long",
      "leverage": 3
    },
    "total_pnl_pct": 356.52,
    "win_rate_pct": 72,
    "backtest_metrics": {
      "total_return_pct": 356.52,
      "win_rate_pct": 72,
      "total_trades": 80,
      "max_drawdown_pct": 18.5,
      "profit_factor": 1.9,
      "sharpe_ratio": 1.4,
      "sortino_ratio": 2.1,
      "calmar_ratio": 1.8,
      "expectancy_pct": 0.62,
      "avg_signals_per_month": 18.4
    },
    "backtest_summary": {
      "BTC": {
        "pnl_pct": 12.5,
        "win_rate": 68.0,
        "trades": 42
      },
      "ETH": {
        "pnl_pct": 24.0,
        "win_rate": 70.0,
        "trades": 38
      }
    }
  }
}
```

- Save `listing_id`. You need it to change or close the listing.
- `listed_coins` are the coins that qualified.
- `run_config` shows how the live signals are created: timeframe, candle source,
  market, direction, and leverage. The values come from the backtest.
- The figures of the listing are a copy. If you change the backtest later, the
  listing keeps them.
- With a saved portfolio, `requested_coins` must be part of its saved coins.

**Errors**

- `400 invalid_public_name`: the title is empty, too long, or has a line break.
- `400 no_eligible_coins`: no coin qualifies.
- `400`: the strategy, the price, or the list of coins is not valid.
- `403`: the strategy belongs to another account.
- `403 multi_timeframe_plan_required`: you need Pro or Investor.
- `404`: the strategy does not exist.
- `409`: the backtest is not complete, too short, without a gain, or out of date.
  Open it and select it again.

:::{dropdown} All codes for 409
| Code | Meaning |
|------|---------|
| `backtest_strategy_version_mismatch` | The backtest used another version. Test again. |
| `backtest_runtime_unavailable` | The backtest cannot be checked. Test again. |
| `backtest_strategy_artifact_unavailable` | The strategy version could not be read |
| `backtest_timeframe_mismatch` | The timeframes of the backtest and the strategy differ |
| `backtest_settings_mismatch` | `divide` differs from the backtest |
| `backtest_compound_required` | The backtest used a fixed or risk-based size |
| `strategy_not_live_compatible` | The strategy looks back too far for live signals |
| `live_market_not_supported` | The market has no live signals |
| `idempotency_conflict` | The key was used with other fields |
:::

## List my listings

```{operation} POST /user?request_type=marketplace_my_listings
:access: key
:permission: read
:summary: Lists your listings with subscribers, earnings, and the latest scan of each coin.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `page_size` | integer | No | Items per page, 1 to 100. Default 25. |
| `last_evaluated_key` | string | No | Cursor from the previous page |

```{request}
{}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "listings": [
      {
        "listing_id": "lst_abc123",
        "public_name": "Trend Takip Edici",
        "strategy_name": "Trend Takip Edici",
        "local_strategy_name": "emacross",
        "status": "active",
        "accepting_subscribers": true,
        "signal_mode": "full",
        "market_type": "spot",
        "asset_class": "crypto",
        "provider": "binance",
        "exchange": "binance",
        "data_source": "binance",
        "trading_enabled": true,
        "timeframe": "4h",
        "listed_coins": ["BTC"],
        "coin_scan_status": {
          "BTC": {
            "last_scanned_at": 1784950300,
            "last_delivered_at": 1784950000,
            "status": "no_signal",
            "reason": "no_signal"
          }
        },
        "billing_period": "monthly",
        "monthly_price_credits": 2,
        "signal_price_credits": 2,
        "subscriber_count": 5,
        "total_signals_delivered": 42,
        "total_credits_earned": 100.0,
        "total_pnl_pct": 12.5,
        "win_rate_pct": 68.0,
        "created_at": 1784000000
      }
    ],
    "last_evaluated_key": "base64...",
    "has_more": true
  }
}
```

| Name | Meaning |
|------|---------|
| `local_strategy_name` | Your own name for the strategy. Only you see it. |
| `accepting_subscribers` | Whether new people can subscribe |
| `total_credits_earned` | What the listing has earned |
| `delete_protected`, `delete_protection_reason` | Why the listing cannot be deleted: `published`, `prepaid`, `subscription_history`, or `signal_history` |
| `coin_scan_status` | The latest scan of each coin |

### What the scan status means

`last_scanned_at` is the time of the latest scan. If the outcome does not change, it
updates at most every five minutes. `last_delivered_at` is the time when a signal was
last handed over for delivery. A coin is missing until its first scan.

| `status` | `reason` | Meaning |
|----------|----------|---------|
| `no_signal` | `no_signal` | The rule was not met |
| `delivered` | none | A signal was sent to subscribers |
| `opened` | `portfolio_entered` | The signal opened a position in the live model |
| `skipped` | `no_slot`, `coin_busy` | All slots, or this coin, were in use |
| `skipped` | `cooldown`, `duplicate_signal` | Too soon after the last signal, or the same signal again |
| `skipped` | `direction_filtered`, `signal_only` | The direction does not fit the listing, or the signal has no exit |
| `skipped` | `no_active_subscription` | Nobody subscribes |
| `skipped` | `publisher_plan_required`, `live_candle_limit` | Your plan is too low, or the strategy looks back too far |
| `error` | `scan_failed`, `strategy_unavailable`, `data_unavailable`, `notification_failed` | Something did not work |
| none | none | Only a delivery time is known |

## Change a listing

```{operation} POST /user?request_type=marketplace_update_listing
:access: key
:permission: write
:effect: Changes a public listing
:summary: Changes the title, the price, or the description of a listing.
```

:::{warning}
A new price turns off the renewal for everyone who subscribes today. They keep the
time they paid for. New subscribers pay the new price.
:::

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `listing_id` | string | Yes | Your listing |
| `public_name` | string | No | The new title, 1 to 64 characters, on one line |
| `monthly_price_credits` | number | No | `0` for free, or 0.1 to 100 |
| `description` | string | No | Up to 500 characters, without HTML |

```{request}
{
  "listing_id": "lst_abc123",
  "monthly_price_credits": 3,
  "description": "Updated description"
}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "listing_id": "lst_abc123",
    "updated_fields": ["monthly_price_credits", "description"],
    "subscriptions_renewal_stopped": 3,
    "note": "Price changed 2 -> 3. Existing subscribers keep their prepaid period; auto-renew is turned off."
  }
}
```

A change of the title alone keeps all subscriptions as they are.

**Errors**

- `400`: there is nothing to change, a value is not valid, or the listing is not
  active.
- `403`: the listing is not yours.
- `404`: the listing does not exist.
- `409`: the listing was closed at the same time.

## Close a listing

```{operation} POST /user?request_type=marketplace_unpublish
:access: key
:permission: write
:effect: Removes the listing from the Marketplace
:summary: Stops new subscriptions and renewals.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `listing_id` | string | Yes | Your listing |

```{request}
{"listing_id": "lst_abc123"}
```

**Response while people still have paid time**

```json
{
  "ok": true,
  "data": {"status": "active", "accepting_subscribers": false, "riders_notified": 5}
}
```

**Response when the listing is closed**

```json
{
  "ok": true,
  "data": {
    "status": "removed",
    "accepting_subscribers": false,
    "riders_notified": 0
  }
}
```

- Subscribers receive signals until their paid time ends. Without subscribers, the
  listing closes at once.
- You can send the request again to see the current state.
- The listing keeps its link to the strategy and the backtest. Only a closed listing
  that never had a subscriber or a signal can be deleted, in the app.
