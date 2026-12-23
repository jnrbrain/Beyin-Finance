---
description: Browse published strategies, subscribe, read reviews, and manage your subscriptions.
---

# Marketplace: follow strategies

In the Marketplace, people publish strategies and others subscribe to their signals.
This page is for subscribers. To offer your own strategy, see
[Marketplace: publish](marketplace-publishing.md).

```{page-operations}
```

## Browse listings

```{operation} GET /tradingdata?request_type=marketplace_browse
:access: guest
:permission: read
:summary: Lists the published strategies with their main figures.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `market_type` | string | No | `spot` or `futures` |
| `timeframe` | string | No | Such as `4h` |
| `coin` | string | No | Only listings with this coin |
| `owner` | string | No | Only listings of this publisher (Beyin ID) |
| `limit` | number | No | Items per page, 1 to 100. Default 50. |
| `cursor` | string | No | `next_cursor` from the previous page |

```{request}
:query: market_type=spot&limit=50
```

**Response**

```json
{
  "listings": [
    {
      "listing_id": "lst_abc123",
      "public_name": "Trend Takip Edici",
      "strategy_name": "Trend Takip Edici",
      "owner": "AB2JK3",
      "description": "EMA crossover strategy",
      "market_type": "spot",
      "asset_class": "crypto",
      "provider": "binance",
      "exchange": "binance",
      "data_source": "binance",
      "trading_enabled": true,
      "timeframe": "4h",
      "signal_mode": "full",
      "leverage": 1,
      "listed_coins": ["BTC", "ETH"],
      "billing_period": "monthly",
      "monthly_price_credits": 2,
      "signal_price_credits": 2,
      "status": "active",
      "total_pnl_pct": 12.5,
      "win_rate_pct": 68.0,
      "subscriber_count": 5,
      "total_signals_delivered": 42,
      "created_at": 1784000000,
      "is_owner": false,
      "subscription_status": "",
      "selected_coins": []
    }
  ],
  "count": 1,
  "next_cursor": "base64...",
  "has_more": true
}
```

| Name | Meaning |
|------|---------|
| `listing_id` | The ID of the listing. Titles can repeat, so use this in requests. |
| `public_name` | The title. Show it as plain text. |
| `strategy_name` | The same title, kept for older programs |
| `monthly_price_credits` | The price for 30 days. `0` is free. `signal_price_credits` repeats this value for older programs. |
| `total_pnl_pct`, `win_rate_pct` | The return and win rate in the backtest |
| `backtest_metrics` | The period (`start_ts`, `end_ts`), the number of trades, and up to 120 points of the return curve (`equity_curve_pct`) |

A start or end of `0` means that the date is not known. A page can be empty while
`has_more` is `true`. Keep reading until it is `false`.

## Get listing detail

```{operation} GET /tradingdata?request_type=marketplace_listing
:access: guest
:permission: read
:summary: Returns everything public about one listing.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `listing_id` | string | Yes | The listing |

```{request}
:query: listing_id=lst_abc123
```

The answer is the listing itself, without `ok` and `data`. The next operation shows
an example of the fields.

**Errors**

- `404`: the listing does not exist or was removed.

## Get listing detail for my account

```{operation} POST /user?request_type=marketplace_listing_detail
:access: key
:permission: read
:summary: Returns a listing together with your own subscription.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `listing_id` | string | Yes | The listing |

```{request}
{"listing_id": "lst_abc123"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "listing_id": "lst_abc123",
    "public_name": "Trend Takip Edici",
    "strategy_name": "Trend Takip Edici",
    "owner": "AB2JK3",
    "description": "EMA crossover strategy",
    "market_type": "spot",
    "asset_class": "crypto",
    "provider": "binance",
    "exchange": "binance",
    "data_source": "binance",
    "trading_enabled": true,
    "timeframe": "4h",
    "leverage": 1,
    "signal_mode": "full",
    "listed_coins": ["BTC", "ETH"],
    "billing_period": "monthly",
    "monthly_price_credits": 2,
    "signal_price_credits": 2,
    "total_pnl_pct": 12.5,
    "win_rate_pct": 68.0,
    "backtest_metrics": {
      "trade_count": 120,
      "win_count": 82,
      "loss_count": 38,
      "win_rate_pct": 68.0,
      "profit_pct": 12.5,
      "max_drawdown_pct": 8.4,
      "profit_factor": 1.72,
      "avg_profit_per_trade_pct": 0.42,
      "avg_win_return_pct": 1.8,
      "avg_loss_return_pct": -1.1,
      "best_trade_pct": 4.6,
      "worst_trade_pct": -3.2,
      "sharpe_ratio": 1.34,
      "sortino_ratio": 1.72,
      "calmar_ratio": 1.49,
      "expectancy_pct": 0.38,
      "exposure_pct": 41.2,
      "avg_holding_hours": 6.5,
      "longest_win_streak": 6,
      "longest_loss_streak": 3,
      "avg_signals_per_month": 18.4,
      "result_view": "saved_portfolio",
      "result_revision": 7,
      "coins": [
        {
          "coin": "BTC",
          "trade_count": 42,
          "win_rate_pct": 71.4,
          "profit_pct": 15.2
        }
      ],
      "result_available": true,
      "equity_curve_pct": [0.0, 4.8, -2.1, 12.5],
      "actual_signal_curve_pct": [12.5, 13.2, 11.9]
    },
    "subscriber_count": 5,
    "total_signals_delivered": 42,
    "created_at": 1784000000,
    "is_owner": false,
    "subscription_status": "active",
    "selected_coins": ["BTC"]
  }
}
```

| Name | Meaning |
|------|---------|
| `is_owner` | Whether the listing is yours |
| `subscription_status`, `selected_coins` | Your subscription. Empty if you have none. |
| `can_view_open_signals` | Whether you may see the prices of open signals. Only the publisher and paying subscribers may. Others get entries with `redacted: true`. |
| `backtest_metrics` | The figures of the backtest that was published. Later changes to the backtest do not change them. |
| `backtest_metrics.coins` | Figures for each coin that passed the checks |

:::{dropdown} More about the figures
- `backtest_metrics.result_view` and `result_revision` tell whether the first result
  or a saved portfolio was published.
- `result_available: false` means that the original backtest can no longer be
  checked. The published figures stay visible.
- For each coin, `portfolio_trade_count` counts the trades inside the portfolio,
  `independent_trade_count` the trades of the coin on its own, and `signal_count`
  all signals, skipped ones included. Add up the first value to get the trades of
  the portfolio. A missing count means that it is not known.
- `equity_curve_pct` has up to 120 points. `drawdown_curve_pct` has a matching point
  for each of them.
- `actual_signal_curve_pct` continues the curve with live signals. It is a model: it
  uses the published number of slots and the latest 1,000 signals. It does not show
  real orders.
- `live_end_ts` is the time of the latest signal.
- `signal_metrics` reports the live signals. `live_signal_count` includes skipped
  signals, and `live_entered_count` counts those that opened a position. The
  performance fields have the same names as in the backtest and count only closed
  positions. Ignore the ratios until `closed_count` is above 0.
:::

### Read the trades of a listing

Add `history=true` to either listing operation. The answer then contains
`backtest_history` with the simulated trades instead of the listing.

```bash
curl 'https://api.beyinfinance.com/tradingdata?request_type=marketplace_listing&listing_id=lst_abc123&history=true&history_sort=date_desc'
```

```json
{
  "backtest_history": {
    "available": true,
    "rows": [
      {
        "coin": "BTC",
        "time": 1767225600,
        "exit_time": 1767232800,
        "entry": 65000,
        "exit_price": 65650,
        "profit_pct": 1,
        "result": "GAIN",
        "side": "long"
      }
    ],
    "total": 1,
    "offset": 0,
    "has_more": false,
    "anchor_index": null
  }
}
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `history` | boolean | Yes | `true` |
| `coin` | string | No | Only this coin. Without it, you get the whole portfolio. |
| `history_offset` | integer | No | The first row, counted from 0 |
| `history_limit` | integer | No | Rows per page, up to 50. Default 25. |
| `history_sort` | string | No | `date_desc`, `date_asc`, `return_desc`, or `return_asc` |
| `history_include_live` | boolean | No | Together with `history_sort`: adds live rows, marked with `live: true` |
| `history_all_signals` | boolean | No | Adds skipped signals with their `skip_reason`, newest first |
| `history_live` | boolean | No | Only live signals, newest first, from the latest 1,000 |
| `history_status` | string | No | With `history_live`: `all` (default), `open`, or `history` for closed and skipped ones |
| `history_entered` | boolean | No | Only signals that opened a position. Works with `history_live` or `history_sort`. |
| `history_at` | number | No | A place on the chart from 0 to 1. The page starts around this trade. |
| `history_anchors` | boolean | No | Adds the points that link the chart to the trades |

- Without a sort order, rows run from the earliest to the latest exit.
- For the next page, use `offset` plus the number of rows you received.
- This view is open to everyone while the listing accepts subscribers. The publisher
  and paying subscribers can always read it with
  [their own account](#get-listing-detail-for-my-account), with the same fields in the
  body.
- `available: false` means that an older listing has no stored trades.
- `400`: the page values are not valid, or the coin is not part of the listing.

:::{dropdown} Fields for a chart
- `anchor_index` is the trade closest to `history_at`.
- With `history_anchors`, `chart` contains the return and the drawdown curve, and
  `anchors` the trade for each point. The first anchor is empty.
- `balance_usd` shows what 100 USD would have become after each trade.
- `balance_impact_pct` is the change of the whole portfolio when a position closes.
  A gain of 10% on a position with half of the balance adds 5%. Use this value
  instead of dividing the trade by the number of slots. It is missing for single
  coins, skipped signals, and open positions.
- `holding_seconds`, `stop_price`, `target_price`, and `close_type` can be present
  for closed trades. `exit_price` is the fill price, which can differ from the stop
  price.
- `signal_total` and `entered_total` count the signals before `history_entered` is
  applied.
:::

## Subscribe

```{operation} POST /user?request_type=marketplace_subscribe
:access: key
:permission: credits
:cost: The price of the listing for 30 days
:summary: Subscribes you to a listing and starts its signals.
```

You need an active plan, demo, or gift, also for a free listing. You cannot
subscribe to your own listing.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `listing_id` | string | Yes | The listing |
| `resume_renewal` | boolean | No | `true` to turn the renewal of an existing subscription on again. This never starts a new subscription and never charges. |
| `selected_coins` | string[] | No | An older field. A subscription always covers every coin of the listing. |

```{request}
{"listing_id": "lst_abc123"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "subscription_id": "sub_5c9f...",
    "listing_id": "lst_abc123",
    "public_name": "Trend Takip Edici",
    "strategy_name": "Trend Takip Edici",
    "active_coins": ["BTC", "ETH"],
    "billing_period": "monthly",
    "monthly_price_credits": 2,
    "signal_price_credits": 2,
    "credits_charged": 2,
    "next_charge_at": 1786600000,
    "expires_at": 1786600000,
    "bindings_created": 2
  }
}
```

- The first 30 days are charged at once. The subscription renews every 30 days until
  you [unsubscribe](#unsubscribe). `next_charge_at` is the next payment.
- The price is paid from `beyin_credits` only. Single signals cost nothing extra.
- If the answer is lost, look at [your subscriptions](#list-my-subscriptions) before you
  send it again.

**Errors**

- `400`: a coin is not valid, the listing is yours, or it is not active.
- `402 insufficient_credits`: not enough credits.
- `403 marketplace_license_required`: you need an active plan.
- `403 plan_coin_limit`: your plan allows fewer coins. The answer includes
  `required_plan` and `required_coins`.
- `403 active_signal_strategy_limit`: your plan has no free place for another
  strategy.
- `404`: the listing does not exist.
- `409`: you already have this subscription.
- `409 subscription_terms_changed`: the price or the coins changed. Open the listing
  again.
- `409 subscription_period_ended`: only with `resume_renewal`. The paid time is over.
- `409 live_market_not_supported`: the market of this listing has no live signals.
- `410`: the listing is closed to new subscribers.
- `503`: nothing was charged. Try again later.

## Unsubscribe

```{operation} POST /user?request_type=marketplace_unsubscribe
:access: key
:permission: write
:effect: Turns off the renewal
:summary: Stops the renewal. The signals continue until the paid time ends.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `subscription_id` | string | Yes | The ID from [your subscriptions](#list-my-subscriptions) |

```{request}
{"subscription_id": "sub_xyz789"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "status": "active",
    "auto_renew": false,
    "pending_end_reason": "cancelled_by_subscriber",
    "subscription_id": "sub_xyz789",
    "expires_at": 1786600000,
    "bindings_removed": 0
  }
}
```

The status stays `active` until `expires_at`. Until then you can turn the renewal on
again with [Subscribe](#subscribe) and `resume_renewal`.

## List my subscriptions

```{operation} POST /user?request_type=marketplace_my_subscriptions
:access: key
:permission: read
:summary: Lists the listings you subscribe to.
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
    "subscriptions": [
      {
        "subscription_id": "sub_xyz789",
        "listing_id": "lst_abc123",
        "public_name": "Trend Takip Edici",
        "strategy_name": "Trend Takip Edici",
        "name": "Trend Takip Edici",
        "creator_beyin_id": "ABC123",
        "selected_coins": ["BTC"],
        "status": "active",
        "end_reason": "",
        "auto_renew": false,
        "pending_end_reason": "cancelled_by_subscriber",
        "billing_period": "monthly",
        "monthly_price_credits": 2,
        "signal_price_credits": 2,
        "signals_received": 12,
        "credits_spent": 2.0,
        "next_charge_at": 1786600000,
        "expires_at": 1786600000,
        "ended_at": 0,
        "created_at": 1784000000,
        "divide": 1,
        "scope": "",
        "run_config": {}
      }
    ],
    "last_evaluated_key": "base64...",
    "has_more": true
  }
}
```

## Get reviews

```{operation} GET /tradingdata?request_type=marketplace_reviews
:access: guest
:permission: read
:summary: Lists the reviews of a listing.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `listing_id` | string | Yes | The listing |
| `limit` | number | No | Items per page, up to 50. Default 20. |
| `cursor` | string | No | `next_cursor` from the previous page |

```{request}
:query: listing_id=lst_abc123&limit=20
```

**Response**

```json
{
  "listing_id": "lst_abc123",
  "reviews": [
    {
      "review_id": "7c6c...",
      "rating": 5,
      "comment": "Great strategy!",
      "timestamp": 1784900000
    }
  ],
  "count": 1,
  "next_cursor": "base64...",
  "has_more": true
}
```

`beyin_id`, when present, is partly hidden, such as `AB***3`.

## Write a review

```{operation} POST /user?request_type=marketplace_review
:access: key
:permission: write
:effect: Publishes a review
:summary: Rates a listing you subscribe to.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `listing_id` | string | Yes | The listing |
| `rating` | number | Yes | 1 to 5 |
| `comment` | string | No | 10 to 500 characters, without links |

```{request}
{
  "listing_id": "lst_abc123",
  "rating": 4,
  "comment": "Great strategy, consistent returns!"
}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "listing_id": "lst_abc123",
    "rating": 4,
    "avg_rating": 4.2,
    "review_count": 8
  }
}
```

Each account can write one review for each listing.

**Errors**

- `400`: the rating or the comment is not valid, or the listing is yours.
- `403`: you have no active subscription to this listing.
- `404`: the listing does not exist.
