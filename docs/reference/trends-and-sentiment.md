---
description: Trend breaks found by the platform, your watchlist of them, and the market mood score.
---

# Trends and sentiment

The platform draws trend lines on many markets and reports when the price breaks
one. It also calculates a score for the mood of the market.

These reports come from the platform. They are not the [signals](signals.md) of your
strategies.

```{page-operations}
```

## List trend breaks

```{operation} GET /tradingdata?request_type=trend_signals
:access: guest
:permission: read
:summary: Lists the latest trend breaks.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `page` | number | No | The page, counted from 0. Pages after the first need an active plan. |
| `limit` | number | No | Items per page, up to 50. Default 50. |

```{request}
:query: page=0&limit=50
```

**Response**

```json
{
  "items": [
    {
      "coin_name": "BTC",
      "graph_type": "240",
      "way": "BUY",
      "timestamp": "1784900000",
      "is_return_to_trend": "false",
      "trend_data": {
        "high_trend": [["1784700000000", "12", "68900.0"], ["1784850000000", "54", "68100.5"]],
        "low_trend": [["1784720000000", "17", "66200.5"], ["1784860000000", "57", "66850.0"]]
      },
      "klines_data": []
    }
  ],
  "page": 0,
  "count": 1,
  "last_page": true
}
```

| Name | Meaning |
|------|---------|
| `coin_name` | The coin |
| `graph_type` | The timeframe in minutes, such as `15`, or `240` for four hours |
| `way` | `BUY` for a break upward, `SELL` for a break downward |
| `timestamp` | The time of the break |
| `is_return_to_trend` | Whether the price came back to the line |
| `trend_data` | The points of the trend lines. See [Get trend break detail](#get-trend-break-detail). |
| `klines_data` | The candles of the chart, up to 200 for each entry |

- This list uses page numbers. Add 1 to `page` until the answer contains
  `last_page: true`. The other pages do not contain this field.
- Every value in the list is text, also numbers and `"false"`.
- The candles make the answer large. Ask for a small `limit`.

**Errors**

- `401`: a page after the first was requested without a key.
- `403`: a page after the first was requested, and your plan has ended.

## Get trend break detail

```{operation} GET /tradingdata?request_type=trend_signal_detail
:access: guest
:permission: read
:summary: Returns one trend break with the points of its trend lines.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `coin_name` | string | Yes | Such as `BTC` |
| `graph_type` | string | Yes | The timeframe, exactly as in the list |
| `timestamp` | string | Yes | The time, exactly as in the list |

```{request}
:query: coin_name=BTC&graph_type=240&timestamp=1784900000
```

**Response**

```json
{
  "item": {
    "coin_name": "BTC",
    "graph_type": 240,
    "way": "BUY",
    "timestamp": 1784900000,
    "is_return_to_trend": false,
    "trend_data": {
      "high_trend": [["1784700000000", "12", "68900.0"], ["1784850000000", "54", "68100.5"]],
      "low_trend": [["1784720000000", "17", "66200.5"], ["1784860000000", "57", "66850.0"]]
    },
    "klines_data": []
  }
}
```

- Each point of a line is `[time in milliseconds, candle number, price]`. Draw the
  line from the first point through the second, up to the break.
- Each candle is a list that starts with the opening time in milliseconds, then the
  open, high, low, and close price, and the volume. For more candles, use
  [Get crypto candles](market-data.md#get-crypto-candles).
- Here, `graph_type` and `timestamp` are numbers, not text.
- `404`: the trend break no longer exists.

## Track a trend break

```{operation} GET /tradingdata?request_type=track_trend_break_signal
:access: key
:permission: write
:effect: Adds the trend break to your watchlist
:summary: Saves a trend break to your watchlist.
```

Trend breaks disappear after a while. A tracked one stays as long as someone tracks
it.

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `coin_name` | string | Yes | Such as `BTC` |
| `graph_type` | string | Yes | The timeframe in minutes, such as `240` |
| `way` | string | Yes | `BUY` or `SELL` |
| `timestamp` | string | Yes | The time of the break, in Unix seconds |

```{request}
:query: coin_name=BTC&graph_type=240&way=BUY&timestamp=1784900000
```

**Response**

```json
{"tracked": true}
```

**Errors**

- `400`: a field is missing.
- `401`: the key is missing.
- `404`: the trend break no longer exists.

## Stop tracking a trend break

```{operation} GET /tradingdata?request_type=untrack_trend_break_signal
:access: key
:permission: write
:effect: Removes the trend break from your watchlist
:summary: Removes a trend break from your watchlist.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `coin_name` | string | Yes | Such as `BTC` |
| `graph_type` | string | Yes | The timeframe in minutes, such as `240` |
| `way` | string | Yes | `BUY` or `SELL` |
| `timestamp` | string | Yes | The time of the break, in Unix seconds |

```{request}
:query: coin_name=BTC&graph_type=240&way=BUY&timestamp=1784900000
```

**Response**

```json
{"tracked": false}
```

**Errors**

- `400`: a field is missing.
- `401`: the key is missing.

## List my tracked trend breaks

```{operation} GET /tradingdata?request_type=tracked_trend_break_signals
:access: key
:permission: read
:summary: Lists the trend breaks on your watchlist.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `limit` | integer | No | Items per page, up to 50. Default 20. |
| `last_key` | string | No | `last_key` from the previous page |

```{request}
:query: limit=20
```

**Response**

```json
{
  "items": [
    {
      "coin_name": "BTC",
      "graph_type": "240",
      "way": "BUY",
      "timestamp": "1720000000",
      "is_return_to_trend": false,
      "klines_data": [],
      "trend_data": {"high_trend": [], "low_trend": []}
    }
  ],
  "last_key": null
}
```

The next page exists as long as `last_key` is not `null`.

The older names `track_signal`, `untrack_signal`, and `tracked_signals` no longer
work. They return `405`.

## Get the market sentiment

```{operation} GET /tradingdata?request_type=trend_indicator
:access: guest
:permission: read
:summary: Returns the current mood score of a market. The default is Bitcoin.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `market_key` | string | No | Symbol and timeframe. Default `BTCUSDT#1h`. In an address, write `#` as `%23`. |

```{request}
:query: market_key=BTCUSDT%231h
```

**Response**

```json
{
  "market_key": "BTCUSDT#1h",
  "item": {"market_key": "BTCUSDT#1h", "timestamp": 1784900000, "score": 61.9, "direction": "BUY"},
  "count": 1,
  "live_candle": {
    "symbol": "BTCUSDT",
    "market": "spot",
    "interval": "1h",
    "open_time": 1784900000000,
    "open": "118000.00",
    "high": "118250.00",
    "low": "117950.00",
    "close": "118180.00",
    "volume": "12.34",
    "close_time": 1784903599999,
    "is_closed": false,
    "fetched_at": 1784901200000,
    "age_seconds": 0,
    "cache_status": "fresh"
  },
  "live_candle_status": "fresh"
}
```

- `score` runs from 0 to 100. `direction` is `BUY`, `SELL`, `NEUTRAL`, or `MIXED`.
- The score uses finished candles only.
- `live_candle` shows the current hour so far, with times in milliseconds. It
  updates about once a minute. `live_candle_status` is `fresh`, `stale`, or
  `unavailable`. In the last case `live_candle` is `null`.
- Ignore fields that this page does not name. They can change.

## Get the sentiment history

```{operation} GET /tradingdata?request_type=trend_indicator_history
:access: guest
:permission: read
:summary: Returns past mood scores.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `market_key` | string | No | Default `BTCUSDT#1h`. In an address, write `#` as `%23`. |
| `limit` | number | No | Items per page, up to 200. Default 200. |
| `before_timestamp` | number | No | `next_before_timestamp` from the previous page |

```{request}
:query: market_key=BTCUSDT%231h&limit=50
```

**Response**

```json
{
  "market_key": "BTCUSDT#1h",
  "items": [{"timestamp": 1784900000, "score": 52.2, "direction": "MIXED"}],
  "count": 1,
  "limit": 50,
  "has_more": true,
  "oldest_timestamp": 1784900000,
  "next_before_timestamp": 1784900000
}
```

## List sentiment breakouts

```{operation} GET /tradingdata?request_type=sentiment_breakout_signals
:access: guest
:permission: read
:summary: Lists the moments when the Bitcoin mood score broke out, oldest first.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `limit` | integer | No | Items per page, 1 to 500. Default 500. |
| `before_timestamp` | integer | No | `next_before_timestamp` from the previous page, in Unix seconds |

```{request}
:query: limit=500
```

**Response**

```json
{
  "market_key": "BTCUSDT#1h#breakout",
  "signals": [{"timestamp": 1784900000, "direction": "BUY", "entry_price": 67000.0, "score": 72}],
  "count": 1,
  "limit": 500,
  "has_more": true,
  "oldest_timestamp": 1784900000,
  "next_before_timestamp": 1784900000
}
```

The next page exists as long as `has_more` is `true`. After the last page,
`next_before_timestamp` is `null`.
