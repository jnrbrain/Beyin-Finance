---
description: Addresses, JSON format, times, prices, long lists, safe retries, and request IDs.
---

# Requests and responses

These rules apply to every operation. The [Education API](education.md) has its
own [rules](education.md#rules-for-all-operations) for money, lists, and errors.

## Address

All paths start with this base address:

```text
https://api.beyinfinance.com
```

The path picks the area. A query parameter picks the operation.

| Path | Area | Operation parameter |
|------|------|---------------------|
| `/user` | Account, strategies, signals, Marketplace, orders | `request_type` |
| `/tradingdata` | Market data and public lists | `request_type` |
| `/backtest` | Backtests | `action` |
| `/ai` | AI chat and market ratings | `request_type` |
| `/` | Public settings of the platform | none |

For example, `POST /user?request_type=account_info` reads your account.

- `POST` operations take their fields as JSON in the request body.
- `GET` operations take their fields as query parameters in the address.

## Response format

`/user` puts the result inside `data`:

```json
{"ok": true, "data": {"plan": "pro"}}
```

`/tradingdata`, `/backtest`, and `/ai` return the result directly:

```json
{"symbol": "BTCUSDT", "bid_price": "67200.10"}
```

New fields can appear at any time. Ignore the ones you do not know. The examples
use sample prices, results, and IDs. Replace values such as `<BEYIN_ID>` with
your own.

## Numbers and times

| Value | Format |
|-------|--------|
| Prices and quantities | Text with a decimal point, such as `"67200.10"`. This keeps every digit. |
| Times | Unix time in **seconds**, such as `1784900000`. |
| Candle and quote times | Unix time in **milliseconds**, such as `1784900000000`. |
| Percent values | A number in percent. `5.46` means 5.46%. |
| Credits | A number, such as `7.35`. |

## Long lists

Long lists arrive in pages. Each answer tells you whether another page exists.

1. Send the first request without a cursor.
2. If `has_more` is `true`, take the cursor from the answer.
3. Send the same request again with that cursor. Change nothing in the cursor.
4. Stop when `has_more` is `false`.

| Area | Cursor in the answer | Where you send it |
|------|----------------------|-------------------|
| `/user` | `last_evaluated_key` | `last_evaluated_key` in the body |
| `/tradingdata` | `next_cursor` | `cursor` in the address |

The few operations that differ say so on their page.

- Keep the filters and the sort order the same on every page.
- A page can be empty while `has_more` is still `true`, because some filters are
  applied after the page is read. Keep going until `has_more` is `false`.
- A changed cursor returns `400`.

## Safe retries

If the connection drops, you may not know whether an action happened. An
idempotency key solves this. You invent the value, and the server uses it to
recognize a repeated request.

1. Create a new random value for each action, for example a UUID.
2. Save it before you send the request.
3. If the answer is lost, send the **same** request with the **same** value.

Most operations take the value in the `Idempotency-Key` header: 8 to 128
characters from letters, digits, `.`, `_`, `:`, and `-`. Order operations take it
in the body as `idempotency_key`. Each operation that supports it says so.

If you send the same value with different fields, the API answers
`409 idempotency_conflict`.

Operations without this support can run twice if you send them twice. After a
lost answer, look at the list or the history first.

## Request IDs

Every answer carries an `X-Correlation-ID` header. Save it in your logs and send
it to support when you report a problem.

You can also choose the value yourself: send `X-Correlation-ID` with 8 to 128
characters from letters, digits, `.`, `_`, `:`, and `-`. Use the same value when
you retry the same action. If the value is not valid, the API creates its own,
which starts with `bf-`.

A request ID helps you find a request. It does not stop an action from running
twice. Use an idempotency key for that.
