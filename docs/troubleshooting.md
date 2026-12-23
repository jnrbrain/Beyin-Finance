---
description: Common problems and the steps that solve them.
---

# Troubleshooting

Find your problem, then follow the steps. [Errors and limits](errors.md) lists
every status and code.

## The key does not work

| You see | Do this |
|---------|---------|
| `401 invalid_credentials` | Check that you send both headers and that no space or line break was copied with the values. If the key was revoked or the secret is lost, create a new key. |
| `401 session_expired` | The key headers did not arrive. Check their names: `X-API-Key` and `X-API-Secret`. |
| `400 mixed_auth_credentials` | Remove the session headers and send only the key. |
| `403 insufficient_api_key_scope` | Read `required_scope`. Create a new key with that permission. |
| `403 first_party_auth_required` | Use the app or the website for this operation. |
| `403` without a code | Check that your plan is active and that the item belongs to you. |
| `503 api_key_store_unavailable` | Wait and try again. Your key is fine. |

## I get "too many requests"

Wait for the number of seconds in `Retry-After`, then try again. If the header is
missing, follow [Try again the right way](errors.md#try-again-the-right-way).

If the reason is `backtest_concurrency_limit` or `strategy_generation_in_progress`,
wait until your running job ends, or cancel it.

## The connection dropped

You do not know whether the server did the work. What to do depends on the
request:

| Request | Do this |
|---------|---------|
| Reading data | Send it again. |
| Creating or editing a strategy | Send the same request with the same `Idempotency-Key`. |
| Starting a backtest | Send the same request with the same `Idempotency-Key` within 24 hours. Without a key, look at [your backtests](reference/backtests.md#list-my-backtests) first. |
| Publishing a listing | The same, within 24 hours. Without a key, look at [your listings](reference/marketplace-publishing.md#list-my-listings) first. |
| Subscribing | Look at [your subscriptions](reference/marketplace.md#list-my-subscriptions) first. |
| Sending an AI chat message | Send the same message with the same `Idempotency-Key`. |
| Placing an order | See the next section. |
| Paying for a course | Repeat with the same key, product, price version, and storefront, or check the [order](education-students.md#get-an-order). |

## An order has an unclear status

The status is `processing` or `unknown_checking` when Binance has not confirmed the
result yet. The order may exist.

1. Do not send a new order.
2. Read the [order history](reference/orders.md#list-my-orders), or look at the
   orders in your Binance account.
3. If you repeat the request, use the same `idempotency_key` and the same values.

## The backtest did not start

| You see | Do this |
|---------|---------|
| `402` | Add credits. The estimate shows `current_credits`. |
| `422 backtest_runtime_limit` | The test is too large. Choose fewer dates, a shorter holding time, or a strategy that looks back less. |
| `400 spot_short_only` | The strategy only sells short. Choose Futures. |
| `400 strategy_timeframe_mismatch` | Use the first timeframe in the `timeframes` list of the strategy. |

## The result is too large

If `history_paginated` is `true`, or the API answers `413 backtest_response_too_large`,
read the trades in pages with
[List trades or signals](reference/backtest-results.md#list-trades-or-signals).

## Someone else changed the item

A `409` with a revision, or `412` in the Education API, means that your copy is
old. Read the item again, look at the changes, and then send your update.

## Contact support

Write to [info@beyinfinance.com](mailto:info@beyinfinance.com) and include:

- the operation and the time in UTC
- the HTTP status and the error code
- the `X-Correlation-ID` header of the answer
- the strategy, job, or listing ID, if there is one

Remove the key, the secret, signed links, and private account details first.
