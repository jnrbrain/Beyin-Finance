---
description: Status codes, error codes, request limits, and when to try again.
---

# Errors and limits

## Read an error

The HTTP status tells you the kind of problem. The body adds a message and often
a code:

```json
{"error": "Invalid API credentials", "code": "invalid_credentials"}
```

- Use the status and `code` (or `reason`) in your program. They stay the same.
- Show `error` or `message` to people. The wording can change.

The [Education API](education.md#errors) puts the same details inside an `error`
object.

## Status codes

| Status | Meaning | Try again? |
|--------|---------|------------|
| `400` | A field is missing or not valid | No. Correct the request. |
| `401` | The key or session is missing, wrong, or revoked | No. Correct the key. |
| `402` | Not enough credits | No. Add credits. |
| `403` | Not allowed: a missing permission, plan, or license | No. |
| `404` | Not found, or not yours | No. |
| `405` | The operation or method does not exist | No. |
| `409` | Conflict with the current state, or a repeated action | Read the current state first. |
| `410` | The operation moved or closed | No. |
| `413` | The answer is too large to send | Ask for pages. |
| `422` | The request breaks a rule of this operation | No. Change the request. |
| `429` | Too many requests | Yes, after the wait time. |
| `500` | An error on the server | Yes, a few times. |
| `502` | The exchange gave no usable answer | Yes, later. |
| `503` | A service is not available for a moment | Yes, later. |

## Codes for keys and sessions

| Code | Meaning | What to do |
|------|---------|------------|
| `invalid_credentials` | The key or secret is wrong, incomplete, or revoked | Check both headers and the key in Settings |
| `insufficient_api_key_scope` | The key lacks the permission in `required_scope` | Create a new key with that permission |
| `first_party_auth_required` | The operation does not accept API keys | Use the app or the website |
| `mixed_auth_credentials` | The request carries a key and a session | Send only one |
| `api_key_store_unavailable` | The server could not check the key. Always with `503`. | Try again later. Keep the key. |
| `session_expired` | No valid session or key was sent | Send both key headers, or sign in again |
| `jwt_required` | An app request to `/backtest` came without its session | Sign in again |
| `invalid_token` | The session sent to `/backtest` is not valid | Sign in again |
| `session_revoked` | The session was closed | Sign in again |

With an API key you meet the first five, and `session_expired` when both key
headers are missing. The rest concern the app and the website. There, treat a
session as ended only when `401` comes with `session_expired`. A `401` alone is
not enough.

## Codes for limits and load

| Reason | Status | Meaning |
|--------|--------|---------|
| `rate_limit_exceeded` | `429` | You sent too many requests in this time window |
| `backtest_concurrency_limit` | `429` | Your account already runs as many backtests as it may. The answer can include `current_running` and `max_concurrent`. |
| `strategy_generation_in_progress` | `429` | Your account already creates as many strategies as it may. The answer includes `max_concurrent`. |
| `backtest_capacity_exceeded` | `429` | The service cannot take the backtest now |
| `temporarily_unavailable` | `503` | A service is not available for a moment |

Each operation lists its own codes on its page.

## Request limits

The API counts your requests in short time windows. The limit depends on the
operation and your account, and it can change. When an answer carries these headers, use their
values:

| Header | Meaning |
|--------|---------|
| `X-RateLimit-Limit` | Requests allowed in this window |
| `X-RateLimit-Remaining` | Requests left in this window |
| `X-RateLimit-Reset` | When the window ends, in Unix seconds |
| `Retry-After` | Seconds to wait. Sent with `429` and some `503` answers. |

An answer over the limit looks like this:

```json
{
  "error": "Rate limit exceeded",
  "reason": "rate_limit_exceeded",
  "retry_after": 15
}
```

## Try again the right way

1. Wait for `Retry-After`, or for `retry_after` in the body.
2. If neither is present, wait 1 second, then 2, then 4, and so on. Add a small
   random delay, and stop after a few attempts.
3. Before you repeat an action that spends credits or places an order, use the
   same [idempotency key](requests.md#safe-retries) or check the current state.

To stay under the limit, slow down when `X-RateLimit-Remaining` falls below 5.
Store market data for a short time instead of asking for it on every screen. Do
not store account data in a shared cache.

Live connections (WebSocket) close with a plain `429` and no wait time. Choose
your own delay there.
