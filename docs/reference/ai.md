---
description: Ask the AI about a market, and read technical ratings.
---

# AI and market ratings

Ask a question in your own words, or read technical ratings without a chat.

Answers and error messages are in Turkish. Some field names are Turkish too: `cevap`
is the answer, `veri` the data, `yorum` the comment, and `hata` the error.

```{page-operations}
```

The older AI operations on `/user` and `/tradingdata` are closed. They return
`410 ai_endpoint_moved`.

## Send a message to the AI chat

```{operation} POST /ai?request_type=ai_chat
:access: key
:permission: credits
:cost: 0.03 credits, returned if it fails
:summary: Answers a question about a market.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `message` | string | Yes | Your question, up to 4,000 characters |

```{request}
:headers: Idempotency-Key: 4e2d1c0b-9a87-4654-8321-0f1e2d3c4b5a

{"message": "BTC için 1 saatlik görünüm nedir?"}
```

**Response**

```json
{"cevap": "...", "veri": {"coin": "BTCUSDT", "market_ratings": []}}
```

Send a new `Idempotency-Key` with each new message. If the connection drops, repeat
the same message with the same key. The server keeps the answer for seven days and
does not charge twice.

**Errors**

- `402`: not enough credits. The body is
  `{"hata": "Yetersiz kredi", "gerekli": 0.03}`.
- `409 ai_chat_in_progress`: the first request is still running. Wait for
  `Retry-After`, then repeat it with the same key.
- `409 idempotency_key_conflict`: the key was used with another message.
- `ai_chat_failed_refunded`: the request failed and the credits came back. Use a new
  key for the next attempt.
- `503`: the AI is not available. The credits came back.

## Get chat history

```{operation} POST /ai?request_type=ai_chat_history
:access: key
:permission: read
:summary: Lists your latest chat messages, newest first.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `limit` | integer | No | Messages, up to 100. Default 50. |

```{request}
:query: limit=50

{}
```

**Response**

```json
{
  "messages": [
    {"role": "assistant", "content": "...", "timestamp": 1784900010},
    {"role": "user", "content": "...", "timestamp": 1784900000}
  ]
}
```

## Get market ratings

```{operation} POST /ai?request_type=market_ratings
:access: key
:permission: read
:summary: Returns technical ratings of a coin for several timeframes.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `coin` | string | No | The pair. Default `BTCUSDT`. |

```{request}
{"coin": "BTCUSDT"}
```

**Response**

```json
{"coin": "BTCUSDT", "market_ratings": []}
```

The ratings cover `15m`, `30m`, `1h`, `2h`, `4h`, `1d`, and `1w`. They describe the
chart. They place no order.

## Get a market analysis

```{operation} POST /ai?request_type=market_analysis
:access: key
:permission: read
:summary: Returns the data behind an analysis of one coin, without a chat answer.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `coin` | string | No | The pair. Default `BTCUSDT`. |
| `vade` | string | No | The timeframe, such as `1h`, or `all` (default) |

```{request}
{"coin": "BTCUSDT", "vade": "1h"}
```

## Get a short commentary

```{operation} POST /ai?request_type=market_commentary
:access: key
:permission: credits
:cost: Free. The key still needs the credits permission
:effect: Creates a text. It changes nothing in your account
:summary: Turns the data of an analysis into a short text in Turkish.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `coin` | string | Yes | The pair |
| `veri` | object | Yes | The data from [Get a market analysis](#get-a-market-analysis) |

```{request}
{"coin": "BTCUSDT", "veri": {"market_ratings": []}}
```

**Response**

```json
{"yorum": "..."}
```
