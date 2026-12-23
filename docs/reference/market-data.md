---
description: Live prices, candles, and trading rules for crypto, forex, and commodities.
---

# Market data

Read prices and candles. These operations need no key, except for the list of coins
for backtests.

```{page-operations}
```

## Get a market quote

```{operation} GET /tradingdata?request_type=market_quote
:access: guest
:permission: read
:summary: Returns the current buy and sell price of one crypto pair.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `symbol` | string | Yes | A USDT pair, such as `BTCUSDT` |
| `market` | string | No | `spot` (default) or `futures` |

```{request}
:query: symbol=BTCUSDT&market=spot
```

**Response**

```json
{
  "symbol": "BTCUSDT",
  "market_type": "spot",
  "bid_price": "67200.10",
  "ask_price": "67200.20",
  "last_price": "67200.15",
  "spread": "0.10",
  "spread_percent": "0.0001488",
  "commission_rate": "0.001",
  "commission_percent": "0.1",
  "taker_commission_rate": "0.001",
  "maker_commission_rate": "0.001",
  "taker_commission_percent": "0.1",
  "maker_commission_percent": "0.1",
  "bids": [["67200.10", "0.50"]],
  "asks": [["67200.20", "0.40"]],
  "depth_limit": 100,
  "depth_source": "binance_depth",
  "timestamp": 1784900000000
}
```

| Name | Meaning |
|------|---------|
| `bid_price`, `ask_price` | The best price of buyers and of sellers |
| `last_price` | The price of the latest trade |
| `spread`, `spread_percent` | The difference between the two prices |
| `bids`, `asks` | The order book: price and quantity |
| `taker_commission_percent`, `maker_commission_percent` | The exchange fee in percent |
| `timestamp` | The time of the quote, in milliseconds |

With `market=futures`, the answer also contains `mark_price`, `funding_rate`, and
`next_funding_time`:

```json
{
  "mark_price": "67200.12",
  "funding_rate": "0.0001",
  "next_funding_time": "1784908800000"
}
```

For a live display, ask every five seconds. Do not use a quote to calculate an
order. Use [Preview an OCO order](orders.md#preview-an-oco-order).

## List market prices

```{operation} GET /tradingdata?request_type=market_ticker
:access: guest
:permission: read
:summary: Lists all crypto pairs with price, change, and volume.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `market` | string | No | `spot` (default) or `futures` |
| `query` | string | No | Part of a symbol, such as `BTC` |
| `favorites` | string | No | Symbols to show first, separated by commas |
| `page` | number | No | The page, counted from 0 |
| `limit` | number | No | Items per page, up to 1,000. Default 500. |

```{request}
:query: market=spot&query=BTC
```

**Response**

```json
{
  "items": [
    {
      "symbol": "BTCUSDT",
      "last_price": "67200.10",
      "change_percent_24h": "1.25",
      "quote_volume_24h": "123456789.0",
      "market_type": "spot",
      "price_precision": 2,
      "favorite": false
    }
  ],
  "page": 0,
  "count": 1,
  "total": 420,
  "last_page": false
}
```

- The list contains only pairs that can be traded now.
- This list uses page numbers. Add 1 to `page` until `last_page` is `true`.
- If the exchange does not answer, you may get recent stored prices with
  `_cache.stale: true`. Tell the person that the prices are old.
- Programs built on Beyin Finance should use this operation instead of asking the
  exchange directly.

## Get crypto candles

```{operation} GET /tradingdata?request_type=get_klines
:access: guest
:permission: read
:summary: Returns past candles of a crypto pair.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `symbol` | string | Yes | A USDT pair, such as `BTCUSDT` |
| `interval` | string | No | `1m`, `3m`, `5m`, `15m`, `30m`, `1h` (default), `2h`, `4h`, `6h`, `8h`, `12h`, `1d`, `3d`, `1w`, or `1M` |
| `limit` | integer | No | Candles, 1 to 1,000. Default 100. |
| `market` | string | No | `spot` (default) or `futures` |
| `start_time` | integer | No | First candle, in Unix milliseconds |
| `end_time` | integer | No | Last candle, in Unix milliseconds |

```{request}
:query: symbol=BTCUSDT&interval=1h&limit=100
```

**Response**

```json
{
  "symbol": "BTCUSDT",
  "interval": "1h",
  "market": "spot",
  "klines": [
    {
      "open_time": 1784900000000,
      "open": "67000.00",
      "high": "67200.00",
      "low": "66900.00",
      "close": "67100.00",
      "volume": "12.5",
      "close_time": 1784903599999,
      "fetched_at": 1784903600000
    }
  ],
  "count": 1,
  "fetched_at": 1784903600000
}
```

**Errors**

- `400`: the exchange does not know the symbol or the interval.
- `502`: the exchange did not answer.

## Get the trading rules of a pair

```{operation} GET /tradingdata?request_type=market_symbol_info
:access: guest
:permission: read
:summary: Returns the smallest order, the price steps, and the markets of a crypto pair.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `symbol` | string | Yes | A USDT pair, such as `BTCUSDT` |

```{request}
:query: symbol=BTCUSDT
```

**Response**

```json
{
  "symbol": "BTCUSDT",
  "spot": true,
  "futures": true,
  "spot_price_precision": 2,
  "futures_price_precision": 2,
  "spot_qty_precision": 5,
  "futures_qty_precision": 3,
  "spot_tick_size": "0.01",
  "spot_quantity_step_size": "0.00001",
  "spot_market_quantity_step_size": "0.00001",
  "spot_oco_quantity_step_size": "0.00001",
  "spot_min_quantity": "0.00001",
  "spot_market_min_quantity": "0.00001",
  "spot_min_notional": "5",
  "spot_min_notional_apply_to_market": true,
  "futures_max_leverage": 5
}
```

- `tick_size` is the smallest price step. `quantity_step_size` is the smallest step
  of the quantity. `min_notional` is the smallest order value in USDT.
- A value can be `null` if it is not known.
- The rules can change. The [preview of an order](orders.md#preview-an-oco-order)
  uses the current ones.

## List coins for backtests

```{operation} POST /user?request_type=available_coins
:access: key
:permission: read
:summary: Lists the coins you can use in backtests and signals.
```

```{request}
{}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "coins": [
      "ADA",
      "AVAX",
      "BNB",
      "BTC",
      "DOGE",
      "DOT",
      "ETH",
      "LINK",
      "SOL",
      "XRP"
    ],
    "count": 285
  }
}
```

The list seldom changes. Store it for a while.

## Get forex and commodity prices

```{operation} GET /tradingdata?request_type=market_live
:access: guest
:permission: read
:summary: Lists the latest prices of currency pairs or commodities.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `category` | string | Yes | `forex` or `commodities` |
| `query` | string | No | Part of a symbol or a name, such as `EUR` |
| `favorites` | string | No | Only these symbols, separated by commas |

```{request}
:query: category=forex&query=EUR
```

**Response**

```json
{
  "items": [
    {
      "symbol": "EURUSD",
      "display_name": "EUR/USD",
      "asset_class": "forex",
      "provider": "dukascopy",
      "data_source": "Data provided by Dukascopy",
      "trading_enabled": false,
      "market_type": "forex",
      "last_price": "1.08",
      "change_percent_24h": "0",
      "quote_volume_24h": "0",
      "price_precision": 5,
      "open_time": 1784899940000,
      "updated_at": 1784900000000
    }
  ],
  "page": 0,
  "last_page": true,
  "source": "dukascopy",
  "stale": false
}
```

- `change_percent_24h` and `quote_volume_24h` are always `"0"` here. They are
  placeholders, not real values.
- `stale` is always `false`. Use `updated_at` to see how old a price is.
- An empty list means that no prices are stored at the moment.
- These instruments cannot be traded through Beyin Finance.

## Get forex and commodity candles

```{operation} GET /tradingdata?request_type=market_candles
:access: guest
:permission: read
:summary: Returns past candles of a currency pair or a commodity.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `category` | string | Yes | `forex` or `commodities` |
| `symbol` | string | Yes | Such as `EURUSD` or `GOLD` |
| `timeframe` | string | No | `1m`, `3m`, `5m`, `15m`, `30m`, `1h` (default), `2h`, `4h`, or `1d` |
| `limit` | integer | No | Candles, 200 to 500. Default 200. |
| `end_time` | integer | No | The latest opening time, in Unix milliseconds |

```{request}
:query: category=commodities&symbol=GOLD&timeframe=1h
```

**Response**

```json
{
  "klines": [
    {
      "open_time": 1784901600000,
      "open": "4275.14",
      "high": "4280.2",
      "low": "4270.63",
      "close": "4276.15",
      "volume": "12.4",
      "close_time": 1784905199999
    }
  ],
  "candles": [
    {
      "open_time": 1784901600000,
      "open": "4275.14",
      "high": "4280.2",
      "low": "4270.63",
      "close": "4276.15",
      "volume": "12.4",
      "close_time": 1784905199999
    }
  ],
  "symbol": "GOLD",
  "interval": "1h",
  "timeframe": "1h",
  "source": "dukascopy",
  "count": 1,
  "archived": true,
  "data_through": 1784901600000
}
```

- `candles` and `klines` contain the same rows, from old to new.
- To go further back, send the oldest `open_time` minus 1 as `end_time`.
- `archived: true` means that the candles come from stored data. They can end before
  today and can have gaps. `data_through` is the time of the latest candle.
- If no candles are available, you may get one candle made from the live price. Its
  opening and closing times are the same.
