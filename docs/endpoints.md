# Beyin Finance Developer API Reference

**Base URL:** `https://api.beyinfinance.com`

All endpoints in this reference are relative to this base URL (for example,
`POST https://api.beyinfinance.com/user?request_type=account_info`).
Sample market prices, strategy metrics, and identifiers are illustrative.
Replace placeholders such as `<BEYIN_ID>` with the corresponding value from
your own authorized request or response.

---

## Authentication

Use the Developer API credential pair on operations that support integrator
authentication.

| Request surface | Authentication |
|--------|----------------|
| Supported authenticated REST operations on `/user`, `/tradingdata`, `/backtest`, and `/ai` | `X-API-Key` + `X-API-Secret` |
| Guest-read routes explicitly marked below | No credential required |
| First-party session operations, including manual signal entry and API key creation and revocation | First-party session |
| [Education](education.md#authentication) | Guest or first-party Bearer session, depending on the operation |

On guest routes, omit both credential headers. Sending an invalid pair returns
HTTP 401. Follow the authentication requirements of each operation.

**Developer API-key example:**

```text
X-API-Key: <API_KEY>
X-API-Secret: <API_SECRET>
Content-Type: application/json
```

Generate an API key from the web dashboard or mobile app. Use the secret exactly
as issued. Keep it in a server-side secret store or local development environment.
Keep it out of browser bundles, mobile builds, URLs, source control, and logs.
Revoke and replace the key if its secret is exposed.

A missing or invalid credential returns HTTP 401 on authenticated routes.
`/user` and `/backtest` operations require a tracked caller identity; selected
`/tradingdata` and `/` routes are guest-accessible as marked below.

| Permission | Example operations |
|------------|--------------------|
| `read` | Account information, market data, strategy detail, backtest estimates and results, order previews |
| `write` | Account settings, strategy or backtest cancellation, saving backtest allocations, publishing or removing a listing |
| `credits` | Strategy generation and AI edits, backtest launches, paid subscriptions, AI chat |
| `trade` | Placing and cancelling supported live Spot OCO orders on a linked Binance account |

The support-program balance is returned separately as `program_credits` by
`account_info`. It can fund strategy creation/revision and backtests, but it is
not accepted for Marketplace subscriptions or renewals, or AI chat. Those
operations use the ordinary `beyin_credits` balance. First-party redeem-code
rewards are returned separately as `redeem_program_credits`; this bucket is
eligible for strategy generation/revision and backtests, but not Marketplace
subscriptions/renewals or AI chat. Eligible strategy and backtest charges use
unexpired support-program credits, then redeem-program credits, then the
ordinary balance; refunds return to the same buckets that were charged. Existing
legacy support-program grants are not migrated from the ordinary balance. Code
redemption itself requires a first-party app session and is not part of the
Developer API-key surface.

New keys always include `read`. The other permissions are independent and
selected at creation. Older keys are read-only. Revoke and recreate a key to
grant additional permissions. An operation denied for missing permission
returns `403 insufficient_api_key_scope` with `required_scope`. Operations
that require first-party authentication return `403 first_party_auth_required`
when called with Developer API credentials. Send one authentication mode per
request.

For a Developer API request to `/backtest`, send the two API-key headers.
Omit the app session headers `jwt_token` and `auth_type`.

### Binance request routing

All client and developer calls use the single REST origin
`https://api.beyinfinance.com/` and the documented `/user` routes. The
application server sends Binance-signed private requests from Beyin Finance's
Binance egress address. When IP restriction is enabled, Binance API keys used
with Beyin Finance must allow `3.120.214.198`.

> **Scope — first-party authentication flows are not a public integrator surface.**
> The first-party sign-in and account-linking flows — login, registration,
> Google linking, and Telegram linking — are owned by the official Beyin Finance
> clients (mobile app, web, Telegram bot) and are intentionally **not documented
> as public integrator endpoints**. Their absence from this reference is by
> design, not an omission. Integrators authenticate with Developer API
> credentials (`X-API-Key` + `X-API-Secret`), not by driving the first-party
> login/registration flows.

> **Note:** Some read-only Trading Data endpoints allow guest access. Requests
> remain subject to service-level protections, and guest access does not
> guarantee availability or throughput. The guest routes are `trend_signals`,
> `trend_signal_detail`, `trend_indicator`, `trend_indicator_history`,
> `sentiment_breakout_signals`, `market_ticker`, `market_live`,
> `market_candles`, `get_klines`, `market_quote`, `market_symbol_info`,
> `platform_notifications`, `community_posts`, `community_chat`,
> `community_leaders`, `marketplace_browse`, `marketplace_listing`,
> `marketplace_reviews`, `economic_public_preview`, and `changelog`.

A rejected or revoked Developer API key carries `"code":
"invalid_credentials"`. See the Errors section for the complete marker table.

If credentials cannot be evaluated because a required service is temporarily
unavailable, the request returns HTTP 503 with
`"code": "api_key_store_unavailable"`. That is an outage to retry, not a
credential to replace.

### Telegram Bot Scope

The Telegram bot can show account and plan information, deliver signals,
manage signal preferences, start strategy and backtest workflows, and guide
manually confirmed Spot order actions. In-chat account registration, sign-in,
and linking buttons open the official Beyin Finance Mini App. The official
website and supported Android builds also offer Telegram sign-in. These are
first-party account flows.

The bot does not collect passwords or persistent Binance or Developer API
credentials in chat. Use the official app or website to manage those
credentials. The bot can issue a short-lived account recovery code in private
chat. Redeem it on the official Beyin Finance recovery page to reset the
password. Integrations should use the documented REST endpoints and their own
Developer API credentials.

### Request correlation

A **correlation ID** is a short identifier you attach to a request so you can
trace it end-to-end — in your own logs and when reporting an issue to support.
Send one logical ID per operation and reuse the *same* value across automatic
retries of that operation, so a retried request is recognisable as the same
logical call rather than a new one.

Send it in the `X-Correlation-ID` request header. The value must be **8–128
characters** and may contain only letters, digits, and the characters
`.` `_` `:` `-`. If you send an invalid or empty value, the API ignores it and
generates its own ID (prefixed `bf-`) so a correlation ID is always present.

The accepted (or generated) value is echoed back in the `X-Correlation-ID`
response header, and it is listed in `Access-Control-Expose-Headers` so
browser-based clients can read it.

**Request:**

```
POST /user?request_type=account_info
X-Correlation-ID: acct-load-2f9a1c7e
```

**Response headers:**

```
X-Correlation-ID: acct-load-2f9a1c7e
Access-Control-Expose-Headers: X-Correlation-ID,X-RateLimit-Limit,X-RateLimit-Remaining,X-RateLimit-Reset
```

If you had sent `X-Correlation-ID: ab` (too short) or omitted the header, the
response would instead carry a server-generated value such as
`X-Correlation-ID: bf-17c3f9a1b2d4e5f6`.

---

## Rate Limits

Application rate limits vary by route and account. `/user` returns the
authenticated account's current limit after its identity has been resolved;
other surfaces may use their own rules. If a response includes the headers
below, use those values for that request. Limits may change; response headers
are authoritative for the current request.

### Rate Limit Headers

Responses from routes with an application rate counter include:

```
X-RateLimit-Limit: 60         # Current route/account limit
X-RateLimit-Remaining: 47     # Requests remaining in the current window
X-RateLimit-Reset: 1784990340 # Unix timestamp when the window resets
```

When rate limited (HTTP 429):
```
Retry-After: 15               # Seconds until reset
```

### Plan Limits

| Plan | Monthly | Annual (-50%) | Max Active Strategies | Max Pairs/Strategy |
|------|---------|---------------|----------------------|-------------------|
| Starter | $10 | $60 | 1 | 1 |
| Plus | $20 | $120 | 2 | 5 |
| Pro | $50 | $300 | 5 | 10 |
| Investor | $100 | $600 | 10 | 20 |

### Payment

Payment behavior depends on the channel:

- **Shopier card purchases are one-time purchases.** They extend your plan for
  the purchased period and do **not** renew automatically. When the period
  ends, you must make another Shopier purchase to keep the plan active.
- **iOS and Android plan purchases are store subscriptions.** They renew
  automatically through the App Store or Google Play until you cancel them in
  the relevant store. Store renewals extend the plan without a new Shopier
  order.

Find your **6-character Beyin ID** in your profile or account info. Purchases
use it to associate your payment with your account.

#### Card payment — Shopier

Pay by card through the Beyin Finance Shopier store:

- **Store:** <https://www.shopier.com/beyinfinance>
- Open the product link for your plan, choose its monthly or annual option, and
  complete checkout. Each plan has one listing; its product selection sets the
  billing period.
- **Important:** during checkout, type your **6-character Beyin ID** into the
  order note field. This is how the payment is matched to your account. If you
  are unsure the note was saved, keep your order email so support can match it
  by e-mail as a fallback.

#### Emergency payment channel — Binance Pay

Binance Pay is retained for emergency use if Shopier is unavailable. It is
hidden from the normal plan checkout. When an owner enables the emergency
checkout, it replaces Shopier in the website, mobile app, and Telegram plan
screens until Shopier is restored. Existing Binance Pay receipts continue to be
reconciled and credited while the checkout is hidden; this visibility switch
does not pause or reset payment processing.

The Account ID is returned by the public platform config only while the
emergency checkout is enabled; this reference does not publish the account ID.

#### Mobile — in-app subscriptions

In the iOS and Android apps, plan purchases are store-managed subscriptions:

- **Android:** Google Play Billing. **iOS:** Apple In-App Purchase (StoreKit).
- Products are the plan × period SKUs (`beyin_<plan>_monthly` /
  `beyin_<plan>_annual`); a single education product is sold as a one-time
  purchase.
- Your Beyin ID is bound to the purchase automatically by the app, so there is
  no note to fill in. Every purchase is **verified server-side** with the store
  before your plan is granted — the app does not unlock a plan on the device
  alone.
- Plan subscriptions **auto-renew** through the App Store / Google Play until
  you cancel them in the store. Renewals and refunds are applied to your Beyin
  Finance plan automatically. The education product is the exception: it is a
  one-time purchase and is not a recurring subscription.

### Client Best Practices

- Read `X-RateLimit-Remaining` from every response
- If `Remaining` < 5, slow down or delay requests
- On 429, wait `Retry-After` seconds before retrying
- Cache public market and platform data where appropriate. Keep authenticated
  account data out of shared caches.

### Backtest Job Status Response Schema

`POST /backtest?action=status`

```json
{
  "action": "status",
  "job_id": "job_1784990340",
  "status": "running",
  "progress_pct": 45,
  "coin_progress": {
    "BTC": {"status": "running", "progress_pct": 45},
    "ETH": {"status": "queued", "progress_pct": 0}
  },
  "active_coins": ["BTC"],
  "queued_coins": ["ETH"],
  "max_active_coins_per_user": 2
}
```

When the account's request rate is exceeded, the API returns HTTP 429 with a
`Retry-After` header. A backtest launch can also return 429 for an active-job or
service capacity limit.

**Rate Limit Response (HTTP 429):**
```json
{
  "error": "Too many requests. Please wait before trying again.",
  "reason": "rate_limit_exceeded",
  "retry_after": 15
}
```

**Service Temporarily Unavailable (HTTP 503):**

When a required service is temporarily unavailable, a request may return HTTP
503. Some responses include a retry delay:

```json
{
  "error": "Service temporarily unavailable; please retry shortly",
  "reason": "temporarily_unavailable",
  "retry_after": 5
}
```

### Common `reason` codes
- `rate_limit_exceeded` (HTTP 429): Your per-minute request limit was exceeded.
- `temporarily_unavailable` (HTTP 503): The request cannot be processed right
  now; retry after the indicated delay.
- `backtest_concurrency_limit` (HTTP 429): A backtest launch cannot be accepted
  while the account is at its current launch limit. Follow `Retry-After` before
  trying again. The response may include account-level `current_running` and
  `max_concurrent` counts.
- `strategy_generation_in_progress` (HTTP 429): You already have the maximum
  number of AI strategy generations running
  (`/user?request_type=strategy_generate`).
  Wait for the current generation to finish and follow `Retry-After` before
  trying again. The response includes `max_concurrent`.
- `backtest_capacity_exceeded` (HTTP 429): The request cannot be accepted right
  now. Retry after the indicated delay.

**Recommended Handling:**
For retryable requests, wait at least the `Retry-After` value or the
`retry_after` JSON value when supplied. Use exponential backoff with jitter
when the response gives no delay. For a write whose outcome is unclear, reuse
the original idempotency key only where the endpoint documents this support.
Otherwise, check the relevant account or job state before submitting again.
`X-Correlation-ID` traces requests and does not deduplicate them.

> These `reason` codes and the `Retry-After` / `retry_after` contract apply to
> the request-facing REST endpoints (the User API and backtest API). Real-time
> WebSocket channels signal overload with a plain `429` close/response without a
> `Retry-After` value — back off client-side when you see one.

---

## Account

### Get Account Info

`POST /user?request_type=account_info`

No body required.

**Response:**
```json
{
  "ok": true,
  "data": {
    "beyin_id": "<BEYIN_ID>",
    "app_theme": "dark",
    "app_language": "en",
    "analytics_consent": null,
    "analytics_consent_updated_at": 0,
    "plan": "pro",
    "beyin_credits": 7.35,
    "program_credits": 10.0,
    "redeem_program_credits": 25.0,
    "license_expires_at": 1790000000,
    "demo_expires_at": 0,
    "active_own_strategies": 3,
    "community_role": "leader",
    "connections": {
      "binance": true,
      "telegram": false,
      "google": true
    },
    "notification_settings": {
      "app": true,
      "announcement": true,
      "account": true,
      "bot": true,
      "telegram": false,
      "mail": false
    },
    "referral": {
      "code": "BF-REF-123",
      "commissions": [
        {
          "commission_id": "payment-1",
          "amount_usdt": 1.25,
          "status": "recorded"
        }
      ],
      "total_commission_usdt": 1.25
    },
    "strategies": {
      "emacross": {
        "name": "emacross",
        "display_name": "EMA Trend Takibi",
        "status": "active",
        "candle_count": 32,
        "direction_mode": "only_long",
        "direction_agnostic": false,
        "signal_mode": "signal_orders",
        "version": 1,
        "visibility": "private"
      }
    }
  }
}
```

`beyin_credits` is the ordinary balance. `program_credits` is the separate
support-program balance returned for newly approved program grants. Its
unexpired balance is available for strategy creation/revisions and backtests;
it cannot pay for Marketplace subscriptions or renewals, or AI chat. The
`redeem_program_credits` field is a separate balance for first-party campaign
code rewards, usable only for strategy creation/revisions and backtests.
Existing legacy support-program balances are not migrated and remain in the
ordinary balance.

The `strategies` map is keyed by the account's stable `strategy_name`. Use
`display_name` for labels when it is present and the map key for strategy
operations.

Connection values are booleans only. Referral entries use the documented
identifier, amount and status fields.

`app_theme` returns the saved `light` or `dark` appearance choice. A `null`
value means the account has yet to choose and the app uses the device
appearance. The account holder can save a choice in the app's settings.
`app_language` is the latest reported UI language (`en` or `tr`), or `null`
when it has yet to be reported. The app resolves language from the device
unless a language was selected on that installation.

`analytics_consent` is the account-wide choice for optional Google Analytics 4
on the web and Firebase Analytics on mobile. `null` means no optional choice has been
saved, and `analytics_consent_updated_at` is a Unix timestamp in seconds (zero
when no choice exists). The choice is shared between the signed-in web and
mobile clients. Firebase Crashlytics crash/error reporting in mobile release
builds is separate from this preference; Firebase retains mobile crash stack
traces, minidumps and associated installation identifiers for 90 days. It does
not control the minimal first-party service activity markers: authenticated
accounts receive at most one platform marker per UTC day,
retained for 180 days. Telegram interaction telemetry stores only a fixed action
category and an HMAC-pseudonymized account key for up to 30 days; message text,
passwords and raw button/callback contents are not stored. When optional
measurement is enabled, a pseudonymous client/app analytics identifier may be
linked to the account for purchase attribution with a 180-day expiry. It is not
used after expiry and is removed after payment or when consent is withdrawn. It
does not grant access to any other account operation.

### Update Analytics Consent

`POST /user?request_type=analytics_consent`

Requires a valid signed-in JWT. Developer API keys are not accepted for this
preference. A choice is optional; declining does not block account or product
features.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `granted` | boolean | Yes | `true` to allow optional Google Analytics 4 / Firebase Analytics measurement, `false` to decline or withdraw this choice. Automatic first-party daily activity markers and fixed-category Telegram telemetry are unaffected. |

```json
{
  "granted": true
}
```

```json
{
  "ok": true,
  "data": {
    "analytics_consent": true,
    "analytics_consent_updated_at": 1784936800
  }
}
```

### Get Login History

`POST /user?request_type=login_history`

Returns the authenticated account's individual login attempts, newest first.
Successful attempts, failed credential checks, and login rate-limit results are
separate events. Each event includes the observed client IP when available, the
platform, device details when available, result, authentication method, and event
time. Android device details contain the manufacturer/model and Android release;
older records may have an empty value. Login events are kept for 180 days and
then expire automatically.

`device_group_id` is a stable SHA-256 digest of the app's install ID and lets the
first-party app group attempts by device. Telegram login events use a SHA-256
digest of the Telegram user ID and leave `ip_address` empty because the webhook
source address belongs to Telegram, not the user. `device_details` is a bounded,
human-readable model/platform label; raw device IDs and Telegram user IDs are not
included in login-event records.

While the login-event table is not configured, the temporary legacy path may
return one `is_legacy_snapshot` record per IP-map entry. Its `result` is
`unknown`; the old map cannot reproduce individual attempts or their outcomes.
Those records have no device group ID.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `page_size` | integer | No | Default 25, min 1, max 100 |
| `last_evaluated_key` | string | No | Opaque account-bound cursor returned by the previous page; send it back unchanged |

```json
{
  "ok": true,
  "data": {
    "logins": [
      {
        "login_id": "a4e912...",
        "device_group_id": "sha256...",
        "ip_address": "192.0.2.10",
        "platform": "android",
        "device_details": "Samsung SM-S928B · Android 15",
        "login_at": 1784936800,
        "result": "success",
        "auth_method": "password",
        "is_legacy_snapshot": false
      }
    ],
    "count": 1,
    "last_evaluated_key": "base64...",
    "has_more": true
  }
}
```

`login_id` is the stable event ID and duplicate-removal key. Group by
`device_group_id` when present; when absent, use model/platform details only as a
best-effort display grouping. A device view may group its individual attempts by
IP, but IP must not be used to infer device identity. Return the opaque cursor
unchanged; malformed, tampered, or cross-account cursors and non-integer page
sizes return HTTP 400.

### Get Credits History

`POST /user?request_type=credits_history`

Returns signed credit movements from all available monthly logs and deposits,
newest first. Positive `amount` values add credits; negative values consume
credits.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `page_size` | integer | No | Default 50, min 1, max 100 |
| `last_evaluated_key` | string | No | Opaque cursor returned by the previous page |

**Response:**
```json
{
  "ok": true,
  "data": {
    "transactions": [
      {"transaction_id": "credit#abc...", "type": "adjustment", "amount": 0.05, "action": "credit_adjustment", "description": "Credit adjustment", "timestamp": 1784936800},
      {"transaction_id": "credit#def...", "type": "spend", "amount": -0.01, "action": "economic_news", "description": "Economic news fetch", "timestamp": 1784936700},
      {"transaction_id": "credit#telegram-reward", "type": "credit", "amount": 0.5, "action": "telegram_link_reward", "description": "Telegram bağlantı ödülü (+0.5 kredi)", "timestamp": 1784936900},
      {"transaction_id": "deposit#payment-1", "type": "deposit", "amount": 5.0, "action": "deposit", "description": "Payment abc12345", "timestamp": 1784900000}
    ],
    "count": 3,
    "last_evaluated_key": "base64...",
    "has_more": true
  }
}
```

**Transaction actions:** `deposit`, `backtest`, `credit_adjustment`, `strategy_generate`, `strategy_refund`, `ai_chat`, `marketplace_signal`, `telegram_link_reward`, `google_link_reward`, `binance_link_reward`

Telegram registration and the first Telegram link to an existing account grant a
one-time `0.5` credit reward. The reward is idempotent per Telegram account and
appears as a positive `telegram_link_reward` transaction in this history.

Automatic recovery details and adjustment reasons are not exposed through the
customer API. Clients should display `credit_adjustment` as a generic balance
correction and rely on the signed `amount`.

The deterministic `transaction_id` is the duplicate-removal key. Return the
opaque cursor unchanged; malformed cursors and non-integer page sizes return
HTTP 400.

### Get License and Demo History

`POST /user?request_type=license_history`

Requires a first-party JWT session. Developer API key authentication is not
accepted because this response contains private payment history. No request
body fields are required.

The response reports whether the account has consumed its one-time demo,
whether it can start the demo now, and the latest 50 successful plan/license
payments. Demo eligibility is limited to accounts with no prior plan purchase
and no active paid or gift license; it is also false after a demo was granted
or used. Purchases are returned newest first. Refunds
remain in the purchase history and are marked with `type: "refund"`.

**Response:**
```json
{
  "ok": true,
  "data": {
    "demo": {"used": true, "eligible": false, "expires_at": 1785542400},
    "license_expires_at": 1788134400,
    "gift_expires_at": 0,
    "purchases": [
      {
        "payment_id": "shopier-order-123",
        "provider": "shopier",
        "previous_plan": "starter",
        "new_plan": "plus",
        "billing_period": "monthly",
        "amount": "20.00",
        "currency": "USD",
        "credits_added": "20",
        "license_seconds_added": 2592000,
        "created_at": 1785542400,
        "match_method": "note_beyin_id",
        "shopier_order_id": "shopier-order-123",
        "type": "payment"
      }
    ],
    "count": 1,
    "has_more": false
  }
}
```

The response omits buyer contact details and provider metadata. `payment_id`
can be passed to `payment_receipt_download` to retrieve a receipt when one is
available.

### Get Binance Balance

`POST /user?request_type=binance_balance`

Requires Binance API keys linked. No body params.

`data.unavailable_wallets`, when present, lists wallets (`spot`, `futures`,
`funding`) whose balances could not be verified. Treat their empty maps as
unavailable. An empty map for any other wallet is a verified empty balance.

`data.spot` totals free and locked balances. When the Spot wallet is verified,
`data.spot_available` maps assets to their positive free balances. An empty map
means there are no positive free balances. The field is omitted when Spot
balances could not be verified.

**Response:**
```json
{
  "ok": true,
  "data": {
    "spot": {"BTC": 0.001, "USDT": 250.0},
    "spot_available": {"BTC": 0.001, "USDT": 200.0},
    "futures": {"USDT": 100.0},
    "funding": {"USDT": 50.0}
  }
}
```

### Get Order History

`POST /user?request_type=order_history`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `status` | string | No | `"active"` (default) includes tracked live entries and open orders. `"closed"` includes closed order and position records as well as closed signal records. |
| `page_size` | integer | No | Default 25, min 1, max 100 |
| `last_evaluated_key` | string | No | Opaque cursor returned by the previous page |

Records are ordered newest first and cover activity tracked by Beyin Finance.
Use [Active Signals](#active-signals) to read signals awaiting review. A closed
signal can appear in order history even when no exchange order was submitted.
Use the record type and exchange status when displaying executed orders.
For a cancellable OCO, pass its account-scoped `order_history_id` and `symbol`
to [Cancel Binance OCO Order](#cancel-binance-oco-order). Return the opaque
cursor unchanged. Malformed cursors, invalid statuses and non-integer page
sizes return HTTP 400.

**Response:**
```json
{
  "ok": true,
  "data": {
    "orders": [
      {
        "order_id": "ord_1784936800",
        "record_type": "oco_order",
        "order_history_id": "order#12345678",
        "timestamp": 1784936800,
        "strategy_name": "emacross",
        "coin": "BTC",
        "symbol": "BTCUSDT",
        "exchange_order_status": "NEW",
        "execution_mode": "real_trade",
        "order_source": "signal",
        "signal_position_key": "pos_1784850000",
        "oco_order_list_id": "12345678",
        "take_profit_price": "67000.00",
        "stop_loss_price": "63000.00"
      }
    ],
    "count": 1,
    "status": "active",
    "last_evaluated_key": "base64...",
    "has_more": true
  }
}
```

### Preview Binance OCO Order

`POST /user?request_type=binance_order_preview`

Developer API credentials need the `read` permission.

Uses the same business fields as `binance_order`, but does **not** place an
exchange order or reserve balance. The API reads current Binance Spot symbol
filters, rounds quantity to an increment valid for both limit and market legs,
rounds prices to the price tick, validates minimums and checks the linked
account's available base-asset balance. Placement is supported for **Spot
long exits only**. A successful preview is not a balance reservation;
execution repeats validation because market, filters and account balances can
change.

**Response:**
```json
{
  "ok": true,
  "data": {
    "symbol": "BTCUSDT",
    "position_side": "BUY",
    "order_side": "SELL",
    "quantity": "0.001",
    "take_profit_price": "67000.00",
    "stop_loss_price": "63000.00",
    "price_precision": 2,
    "quantity_precision": 3,
    "minimum_notional": "5",
    "minimum_quantity": "0.00001",
    "maximum_quantity": "9000",
    "price_tick_size": "0.01",
    "quantity_step_size": "0.00001",
    "stop_loss_execution": "market",
    "balance_asset": "BTC",
    "available_balance": "0.010",
    "required_balance": "0.001",
    "balance_verified": true,
    "market_type": "spot",
    "leverage": 1,
    "order_source": "signal",
    "signal_position_key": "pos_1784850000",
    "irreversible": true
  }
}
```

`position_side` is the user's position direction (`BUY` means a long Spot
holding); `order_side` is the actual Binance order side (`SELL`). This endpoint
does not create an entry buy. It attaches exits to an existing Spot balance.
`stop_loss_price` is a trigger price; after it triggers, a market sell executes
at the available price and can slip. The TP leg is a `LIMIT_MAKER` sell at
`take_profit_price`. Binance may reject a TP price that would immediately take
liquidity.

`market_type` is always `"spot"` and `leverage` is always `1`; Futures order
placement is not permitted. The preview returns actual normalized values and
the filter increments used. Clients should show those returned values in the
confirmation step rather than relying on locally rounded inputs.

`idempotency_key` is required for placement, not for preview. If the client
creates it before preview, it must reuse it for the matching placement and all
retries. Use the same `quantity`, TP and SL values from the preview response.

The client must obtain a successful preview and require explicit user
confirmation before calling `binance_order`.

### Place Binance OCO Order

`POST /user?request_type=binance_order`

Developer API credentials need the `trade` permission. This operation places a real Spot OCO
(One-Cancels-Other) exit on Binance for an existing long
balance. The TP leg is a `LIMIT_MAKER` sell. The SL leg is a `STOP_LOSS`
market sell: `stop_loss_price` triggers the sale, but the final fill price is
not guaranteed and may be lower during fast markets. Binance cancels the other
leg when one leg completes. The implementation uses Binance's current
`POST /api/v3/orderList/oco` route: `aboveType=LIMIT_MAKER` with
`abovePrice` for take-profit, and `belowType=STOP_LOSS` with
`belowStopPrice` for the stop trigger. It does not send a stop-limit price or
time-in-force because the stop leg is a market order. See Binance's
[Spot REST API reference](https://developers.binance.com/en/docs/products/spot/rest-api).

Requires Binance API keys linked.

:::{important}
Before using this endpoint, the user's Binance API key must allow Spot trading and account/balance reads. Keep withdrawals disabled. If the key is IP-restricted, allow the current Beyin Finance Binance egress address:

`3.120.214.198`

Binance may reject signed requests if this address is not included in the key's IP allowlist.
:::

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `symbol` | string | Yes | e.g. `"BTCUSDT"` |
| `side` | string | Yes | Position direction. Spot long exits require `"BUY"`; `"SELL"` short positions are not supported |
| `quantity` | string | Yes | Base-asset amount to sell. Preview normalizes this to the Binance Spot limit and market quantity increments |
| `entry_price` | string | No | Optional reference price recorded with the order; it does not submit an entry order |
| `take_profit_price` | string | Yes | TP limit-sell price. Preview normalizes it to the symbol's price tick |
| `stop_loss_price` | string | Yes | SL market-sell trigger price. It is not a guaranteed execution price |
| `market_type` | string | No | Must be `"spot"` (default). `"futures"` is rejected with HTTP 403 — futures order placement is prohibited (see note below). |
| `order_source` | string | Yes | `"signal"` to link the exit to an owned, active `signal_orders` signal. `"independent"` for a standalone exit. |
| `signal_position_key` | string | Conditional | Opaque signal position key required for `order_source=signal`; forbidden for independent orders |
| `idempotency_key` | string | Yes | 16-128 letters, numbers, `_` or `-`; reuse the same key for retries of the same order |

:::{warning}
Send decimal values as strings. Price decimal-place counts alone do not capture
increments such as `0.05`; the preview rounds to and returns the actual
`price_tick_size` and `quantity_step_size` values used.
:::

:::{note}
- The preview reports the normalized prices, quantity, minimums, tick size and quantity increment. Confirm the values that the API will actually submit.
- During preview and immediately before a real submission, the API validates
  account balance and order constraints again.
- The same idempotency key must be reused for retries of the same logical order.
- For `order_source=signal`, pass the `position_key` from [Active Signals](#active-signals)
  as `signal_position_key`. The order and signal must use the same symbol and market.
- Spot OCO is an exit for an existing base-asset balance. It does not buy the
  coin or create a short position.
- The stop-loss is a market sell after its trigger. Price gaps and low liquidity
  can cause slippage; the trigger price is not a guaranteed fill price.
:::

:::{warning}
**Futures order placement is not available.** Futures market data and
backtesting remain separate capabilities; live OCO submission accepts Spot
only and rejects `market_type="futures"` with HTTP 403.
:::

**Example body:**
```json
{
  "symbol": "BTCUSDT",
  "side": "BUY",
  "quantity": "0.001",
  "entry_price": "65000.00",
  "take_profit_price": "67000.00",
  "stop_loss_price": "63000.00",
  "market_type": "spot",
  "order_source": "signal",
  "signal_position_key": "pos_1784850000",
  "idempotency_key": "idem_1784990000"
}
```

**Response:**
```json
{
  "ok": true,
  "data": {
    "order_list_id": "12345678",
    "client_order_id": "exchange_client_order_id",
    "symbol": "BTCUSDT",
    "side": "SELL",
    "quantity": "0.00100",
    "take_profit_price": "67000.00",
    "stop_loss_price": "63000.00",
    "take_profit_order_type": "LIMIT_MAKER",
    "stop_loss_execution": "market",
    "orders": [
      {"symbol": "BTCUSDT", "orderId": 111, "type": "LIMIT_MAKER"},
      {"symbol": "BTCUSDT", "orderId": 222, "type": "STOP_LOSS"}
    ],
    "signal_position_key": "pos_1784850000",
    "order_source": "signal",
    "idempotency_key": "idem_1784990000",
    "status": "submitted"
  }
}
```

Repeating the same idempotency key for the same logical order returns the
stored response with `idempotent_replay=true`.

```json
{"ok": true, "data": {"status": "processing", "idempotency_key": "idem_1784990000", "message": "Order submission is being verified."}}
```

If Binance definitively rejects the request, the API returns an actionable
error and remembers the idempotency result. If the same key is still being
processed, the API returns HTTP 202 with `status: "processing"`. If the
exchange response is ambiguous (for example, a timeout or server error after
submission), the API first queries Binance using the same OCO client order ID.
A recovered order is returned as submitted. If the result still cannot be
verified, it returns HTTP 202 with `status: "unknown_checking"`. For either
pending state, the client must keep the same key and must not submit a
duplicate. Refresh `order_history` before taking another action.

**Errors:**
- 400: Invalid fields, unsupported Spot short direction, invalid source/link combination, invalid idempotency key, insufficient balance, or a locally detected filter/minimum violation
- 403: Futures submission or Binance credential/permission rejection
- 404: A linked active signal does not exist for the authenticated user
- 409: The key was reused with a different order, or the linked signal does not match the symbol
- 422: Binance definitively rejected the order or its exchange-side order filters failed
- 429: Binance rate limit; `retry_after` may be present
- 503: Filters, balance or a required service could not be verified; the order was not submitted
- 202: Submission is still processing or its outcome is ambiguous; check `order_history` and do not duplicate the order

### Cancel Binance OCO Order

`POST /user?request_type=binance_order_cancel`

Developer API credentials need the `trade` permission. Cancels a real, active Spot OCO order that
belongs to the authenticated account. The API verifies the `order_history_id`
against Beyin Finance's stored order record,
checks the current Binance order-list state, and then requests cancellation.
If a TP or SL leg completes first, the API reports that the order is already
closed instead of claiming it was cancelled. A timeout is reconciled against
Binance before a final result is returned.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `symbol` | string | Yes | USDT Spot pair, e.g. `"BTCUSDT"` |
| `order_history_id` | string | Yes | Account-scoped ID returned by `order_history` |

**Example body:**
```json
{"symbol": "BTCUSDT", "order_history_id": "order#12345678"}
```

**Response:**
```json
{
  "ok": true,
  "data": {
    "status": "cancelled",
    "cancelled": true,
    "exchange_status": "ALL_DONE",
    "order_history_id": "order#12345678",
    "order_list_id": "12345678",
    "symbol": "BTCUSDT",
    "local_status_synced": true
  }
}
```

`status` can be `cancelled`, `already_closed`, `already_filled`, or
`unknown_checking`. For `unknown_checking` (HTTP 202), refresh `order_history`
before retrying. HTTP 404 means no matching account-owned active Spot OCO was
found; HTTP 409 means the stored record cannot be cancelled as a Spot OCO.

### Get Notifications

`POST /user?request_type=notifications_list`

Returns personal notifications newest first.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `page_size` | integer | No | Default 50, min 1, max 100 |
| `last_evaluated_key` | string | No | Opaque cursor returned by the previous page |

**Response:**
```json
{
  "ok": true,
  "data": {
    "notifications": [
      {
        "id": "ntf_1784900000_example",
        "type": "backtest_completed",
        "title": "Backtest completed",
        "body": "Momentum started: 12 signals and 4 trades.",
        "timestamp": 1784900000,
        "read": false,
        "data": {
          "job_id": "BCKTST_example",
          "strategy_name": "momentum225",
          "coin": "BTC",
          "timeframe": "1h"
        }
      }
    ],
    "count": 1,
    "last_evaluated_key": "base64...",
    "has_more": true
  }
}
```

The cursor encodes the last `(timestamp, id)` ordering key and must be returned
unchanged. `has_more=false` with a null cursor is the final page. A malformed
cursor or non-integer page size returns HTTP 400.

Each notification has a `type` and may include a type-specific `data` object.
Strategy lifecycle notifications use `strategy_created` and `strategy_failed`;
their `data` may contain `strategy_name`, `generation_id`, and `open_editor`.
Backtest lifecycle notifications use `backtest_started`, `backtest_completed`,
and `backtest_failed`; their `data` contains `job_id` and may also include
`strategy_name`, `coin`, and `timeframe`. Clients can use these fields to open
the corresponding strategy editor or backtest job. Channel delivery follows
the user's notification preferences; email also requires a configured SES
sender in the deployment.

### Mark Notifications Read

`POST /user?request_type=notifications_mark_read`

Mark one notification:

```json
{"notification_id": "notification_1784900000"}
```

**Response:**
```json
{"ok": true, "data": {"notification_id": "notification_1784900000", "read": true}}
```

Mark every unread notification:

```json
{"all": true}
```

**Response:**
```json
{"ok": true, "data": {"marked_read": 4}}
```

Exactly one of `notification_id` or `all=true` is required. Unknown notification
IDs return 404.

### List Referred Users

`POST /user?request_type=referral_list`

No body required. Returns the users who registered using the caller's Beyin ID
as their reference code, newest first. Referred users' IDs are **masked**
(first two and last two characters visible) — full IDs are never exposed.

**Response:**
```json
{
  "ok": true,
  "data": {
    "referrals": [
      {
        "beyin_id_masked": "AB**23",
        "joined_at": 1784900000,
        "plan": "starter"
      }
    ],
    "count": 1
  }
}
```

`joined_at` is a Unix timestamp in seconds. `plan` is the referred user's
current plan identifier (`starter` when no higher plan is active).

### Redeem Referral Commission

`POST /user?request_type=referral_redeem`

Converts available (unredeemed) referral commission into **Beyin Credits**,
instantly. You earn a commission on referred users' payments — the default rate
is **20%** and may be adjusted per account — and the credited balance is
spendable inside Beyin Finance the same as any other credit.

Commission is redeemed **as credits only** — there is no cash/USDT withdrawal
and therefore no payout or KYC step for referral earnings. (Instructor course
earnings are a separate system with its own payout flow; see the Education API
reference.)

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `redeem_type` | string | Yes | Must be `credits` |
| `amount` | number | Yes | USDT-denominated amount, **minimum 1**, at most the available balance |

**Response:**
```json
{"ok": true, "data": {"redeem_type": "credits", "amount": 5.0, "status": "completed"}}
```

Sending any `redeem_type` other than `credits`, or an `amount` below 1, returns
HTTP 400.

### Set Inviter / Referral ID

`POST /user?request_type=set_inviter`

Sets the 6-character Beyin ID of the user who invited the caller. This endpoint is only available if no referral ID has been set previously and the user registered within the last 30 days.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `inviter_id` | string | Yes | 6-character uppercase alphanumeric Beyin ID of the inviter |

**Validation Rules:**
- Must be a valid 6-character alphanumeric code (`^[A-Z0-9]{6}$`).
- Cannot be the caller's own Beyin ID.
- Cannot be changed once set.
- Submit within 30 days of registration.
- The inviter Beyin ID must belong to an active account. An unavailable ID returns HTTP 404.

**Response:**
```json
{
  "ok": true,
  "data": {
    "inviter_id": "ABC123",
    "message": "Inviter ID set successfully"
  },
  "timestamp": 1787098000
}
```

---

## User Preferences & Favorites

### Update Favorite Coins

`POST /user?request_type=favorite_coin`

Adds or removes a cryptocurrency trading pair from the user's synced favorites list stored in their profile.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `symbol` | string | Yes | Asset pair symbol, e.g. `BTCUSDT` |
| `action` | string | No | `add` (default) or `remove` |

**Validation Rules:**
- `symbol` is required and automatically converted to uppercase.
- Maximum 100 favorite coins allowed per user profile.

**Response:**
```json
{
  "ok": true,
  "data": {
    "symbol": "BTCUSDT",
    "action": "add",
    "favorites": ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
  },
  "timestamp": 1787098000
}
```

---

## Developer API Key Management

The dashboard is designed for one active Developer API key per account.
To replace it, revoke the current key, check its status, then create a new
one. Pause requests that use the old key before rotating it.
Generating and revoking a key require a first-party session. The owner can read
key status with a first-party session or their Developer API key.

### Generate API Key

`POST /user?request_type=api_key_generate`

Creates a new Developer API key. The generated secret is returned **once** and
cannot be retrieved afterward.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `label` | string | Yes | Human-readable label for the key (1-64 characters) |
| `permissions` | string[] | No | Default: `["read"]`. Optional permissions are `write`, `credits`, and `trade`. Every key includes `read`. |

**Response:**
```json
{
  "ok": true,
  "data": {
    "api_key": "<API_KEY>",
    "api_secret": "<API_SECRET>",
    "scope_version": 1,
    "permissions": ["read"]
  }
}
```

:::{warning}
Copy `api_secret` to a secure store when the response arrives. The status
operation never returns the secret. If the creation response is lost, check
key status from your signed-in account before attempting another creation.
If a key exists and you did not receive its secret, revoke it before creating
a replacement.
:::

**Errors:**
- 400: "Label must be 1-64 characters"
- 400: "Maximum 1 API key allowed. Delete your existing key first."
- 403: "api_key_generate requires JWT authentication"
- 503: Temporary service unavailability (`"code": "api_key_store_unavailable"`).
  Check key status once the service is reachable before retrying creation.

### Get API Key Status

`POST /user?request_type=api_key_status`

Returns the status of your single active Developer API key. Because each user
may hold only one key, this reports whether a key exists and its metadata rather
than a list. A first-party session or the current key may authenticate this
request. The secret is never returned by this operation.

**Response:**
```json
{
  "ok": true,
  "data": {
    "has_key": true,
    "key": {
      "api_key": "<API_KEY>",
      "label": "Trading dashboard",
      "permissions": ["read"],
      "created_at": 1787098000
    },
    "max_keys": 1,
    "scope_version": 1
  }
}
```

When no key exists, `has_key` is `false` and `key` is `null`.

**Errors:**
- 503: Temporary service unavailability (`"code": "api_key_store_unavailable"`);
  retry with backoff.

### Revoke API Key

`POST /user?request_type=api_key_revoke`

Revokes your Developer API key. Allow for a brief delay before the change is
visible across endpoints and in key status. A revoked key cannot be recovered.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `api_key_id` | string | Yes | The API key ID to revoke |

**Response:**
```json
{"ok": true, "data": {"deleted": true}}
```

**Errors:**
- 400: "api_key_id required"
- 403: "api_key_revoke requires JWT authentication"
- 403: "Key not found or not owned by user"
- 503: Temporary service unavailability (`"code": "api_key_store_unavailable"`).
  Check key status from your signed-in account once the service is reachable.
  Retry revocation if the key remains active.

### Authentication Flow (Developer API Keys)

Send both `X-API-Key` and `X-API-Secret` on requests to operations that support
Developer API credentials. The observable behavior is:

1. Valid key and secret: the request is authenticated and processed.
2. An incomplete pair, unknown key, incorrect secret, or fully revoked key:
   HTTP 401 with `"code": "invalid_credentials"`. Omitting both headers uses the
   operation's ordinary guest or authentication rules.
3. Credentials could not be evaluated because the service is temporarily
   unavailable: HTTP 503 with `"code": "api_key_store_unavailable"`. Your
   credentials were never checked, so this is not a reason to rotate them —
   retry with backoff.

A rejected or revoked Developer API key never silently downgrades to guest
access. The same 503 applies on `/tradingdata` when `X-API-Key` /
`X-API-Secret` are supplied: an unavailable key store is reported as an outage.

---

## Economic News

### Get Economic News

`POST /user?request_type=economic_news`

**Free** for every authenticated user — no credit cost and no plan requirement.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `limit` | number | No | Max items per page (default 20, max 50) |
| `cursor` | string | No | Opaque pagination cursor (`next_cursor` from previous page) |
| `last_evaluated_key` | string | No | Alias for `cursor` |

**Example body:**
```json
{
  "limit": 20,
  "cursor": "ZXlKaF..."
}
```

**Response:**
```json
{
  "ok": true,
  "data": {
    "news": [
      {
        "id": "a3b2c1d4e5f6",
        "type": "news",
        "title": "Fed signals steady policy outlook amid cooling inflation",
        "summary": "FOMC members emphasized balanced risk assessment...",
        "source": "bloomberg",
        "url": "https://...",
        "classification_status": "classified",
        "sentiment": "MILDLY_BULLISH",
        "sentiment_label": "MILDLY_BULLISH",
        "sentiment_score": 2,
        "impact": "HIGH",
        "confidence": 0.88,
        "expected_volatility": "HIGH",
        "category": "FED",
        "affected_coins": ["BTC", "ETH"],
        "affected_markets": ["CRYPTO", "EQUITY"],
        "country": "US",
        "published_at": "2026-08-30T13:30:00+00:00",
        "classified_at": "2026-08-30T13:34:00+00:00",
        "timestamp": 1788096600
      }
    ],
    "has_more": true,
    "next_cursor": "ZXlKaF...",
    "last_evaluated_key": "ZXlKaF...",
    "cost_credits": 0.0
  },
  "timestamp": 1788097000
}
```

`classification_status` is `classified` when the analysis is available and
`unclassified` while a source article is waiting for a successful retry. For
an unclassified item, sentiment, impact, confidence, and volatility are empty
or zero; clients must show that analysis is pending instead of presenting a
neutral rating. Old records without this field are treated as classified.

If no matching items exist, `news` is an empty array. The API does not invent
sample news. **Errors:** 400 if the cursor is invalid; 503 if the data store is
temporarily unavailable.

### Get Daily News Sentiment Index

`POST /user?request_type=economic_news_sentiment_history`

**Free** for every authenticated user. The response contains completed daily
points in ascending date order. Days follow `Europe/Istanbul`; the current,
incomplete day is not included. The default window is 90 days and the maximum
is 365 days. Each point includes positive, neutral, negative, high-impact,
medium-impact, and low-impact article counts, plus six sentiment-by-impact
counts. `important` means high or medium impact; `low_impact` means low impact.
The anonymous marketing preview is described below.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `days` | number | No | Number of completed calendar days (default 90, range 1–365) |

Each daily index is bounded to `-5..+5`. Every classified, relevant article is
weighted by classifier confidence and impact (`HIGH` 1.5, `MEDIUM` 1.0, `LOW`
0.5). The score blends 60% weighted directional balance
`(positive_weight - negative_weight) / effective_weight` with 40% normalized
weighted classifier score `(weighted_mean / 5)`. Neutral articles remain in the
effective-weight denominator, so a mostly neutral day stays close to zero. The
blended value is multiplied by `5 * (1 - exp(-effective_weight / 20))`; sparse
days are damped while sustained one-sided, strongly scored coverage can
approach `-5` or `+5`. Unclassified, irrelevant, `NONE`-impact, and
index-excluded items do not affect the score or aggregate counts. `index` is
`null` when a day has no eligible weighted analysis; its `sample_count` is still
returned so clients can show a gap instead of a neutral zero.

**Example body:**
```json
{
  "days": 90
}
```

**Response:**
```json
{
  "ok": true,
  "data": {
    "timezone": "Europe/Istanbul",
    "scale": {"min": -5, "max": 5},
    "days": 90,
    "points": [
      {
        "date": "2026-12-14",
        "timestamp": 1797195600,
        "index": 1.42,
        "sample_count": 8,
        "weighted_sample_count": 8,
        "positive_count": 5,
        "neutral_count": 2,
        "negative_count": 1,
        "high_impact_count": 3,
        "medium_impact_count": 4,
        "low_impact_count": 1,
        "positive_important_count": 4,
        "positive_low_impact_count": 1,
        "neutral_important_count": 2,
        "neutral_low_impact_count": 0,
        "negative_important_count": 1,
        "negative_low_impact_count": 0,
        "confidence": 0.81
      },
      {
        "date": "2026-12-15",
        "timestamp": 1797282000,
        "index": null,
        "sample_count": 0,
        "weighted_sample_count": 0,
        "positive_count": 0,
        "neutral_count": 0,
        "negative_count": 0,
        "high_impact_count": 0,
        "medium_impact_count": 0,
        "low_impact_count": 0,
        "positive_important_count": 0,
        "positive_low_impact_count": 0,
        "neutral_important_count": 0,
        "neutral_low_impact_count": 0,
        "negative_important_count": 0,
        "negative_low_impact_count": 0,
        "confidence": null
      }
    ],
    "cost_credits": 0.0
  },
  "timestamp": 1797422400
}
```

Daily points are upserted by the Economic Data collector and are retained as
historical summaries after individual news rows expire. **Errors:** 400 if
`days` is outside 1–365; 503 if the data store is temporarily unavailable.

### Get Public Economic News Preview

`GET /tradingdata?request_type=economic_public_preview&days=90`

No credentials are required. This limited preview returns at most the newest
relevant news item, the nearest upcoming calendar event, and completed daily
sentiment points. It does not expose the rest of the live feed. Daily points
cover `Europe/Istanbul`, are returned in ascending date order, and include the
volume-damped weighted index from `-5` to `+5`, positive/neutral/negative counts,
and high/medium/low-impact counts, as well as positive/neutral/negative counts
split between important (high + medium) and low-impact news.
The default history window is 90 days and the maximum is 365 days. Responses
are cacheable for three minutes.

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `days` | number | No | Completed calendar days (default 90, range 1–365) |

**Response:**
```json
{
  "ok": true,
  "data": {
    "timezone": "Europe/Istanbul",
    "scale": {"min": -5, "max": 5},
    "days": 90,
    "news": [{"id": "news_123", "title": "Latest market news", "source": "example", "timestamp": 1797420000}],
    "calendar": [{"id": "cal_123", "title": "Next economic event", "event_time": "2026-12-18T13:30:00Z", "timestamp": 1797600600}],
    "points": [{
      "date": "2026-12-15",
      "timestamp": 1797282000,
      "index": 1.42,
      "sample_count": 8,
      "positive_count": 5,
      "neutral_count": 2,
      "negative_count": 1,
      "high_impact_count": 3,
      "medium_impact_count": 4,
      "low_impact_count": 1,
      "positive_important_count": 4,
      "positive_low_impact_count": 1,
      "neutral_important_count": 2,
      "neutral_low_impact_count": 0,
      "negative_important_count": 1,
      "negative_low_impact_count": 0
    }],
    "generated_at": "2026-12-17T10:00:00+00:00"
  },
  "timestamp": 1797501600
}
```

**Errors:** 400 if `days` is outside 1–365; 503 if the Economic Data table is
temporarily unavailable.

### Get Economic Calendar

`POST /user?request_type=economic_calendar`

**Free** for every authenticated user — no credit cost and no plan requirement.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `limit` | number | No | Max items per page (default 20, max 50) |
| `mode` | string | No | `"upcoming"` (default) for upcoming events, or `"history"` for past events archive |
| `history` | boolean | No | Alternative to `mode="history"` |
| `horizon_days` | number | No | Number of upcoming days to include when `mode="upcoming"` (default 7, max 30) |
| `cursor` | string | No | Opaque pagination cursor (`next_cursor` from previous page) |
| `last_evaluated_key` | string | No | Alias for `cursor` |

**Example body:**
```json
{
  "limit": 20,
  "mode": "upcoming",
  "horizon_days": 7
}
```

**Response:**
```json
{
  "ok": true,
  "data": {
    "calendar": [
      {
        "id": "cal_us_cpi_20260830",
        "type": "calendar",
        "title": "Core PCE Price Index m/m",
        "source": "forexfactory",
        "scheduled_date": "2026-08-30T12:30:00Z",
        "event_time": "2026-08-30T12:30:00+00:00",
        "classification_status": "source",
        "impact": "HIGH",
        "forecast": "0.2%",
        "previous": "0.3%",
        "country": "US",
        "timestamp": 1788093000
      }
    ],
    "has_more": true,
    "next_cursor": "ZXlKaF...",
    "last_evaluated_key": "ZXlKaF...",
    "mode": "upcoming",
    "cost_credits": 0.0
  },
  "timestamp": 1788097000
}
```

Calendar entries are ingested directly from the source calendar. Their impact
is the source-provided impact tier; they do not depend on AI news
classification. `classification_status` is `source`. If no matching events
exist, `calendar` is an empty array; no sample events are generated.

**Errors:** 401 if unauthenticated, 400 if the cursor is invalid, or 503 if the
data store is temporarily unavailable.

---

## Strategy


### Create Strategy

`POST /user?request_type=strategy_generate`

Send an `Idempotency-Key` header (8–128 characters; letters, numbers, `.`,
`_`, `:`, and `-`) and preserve it when retrying the same request. The mobile
and web clients generate this header automatically. Reusing the same key with
the same body returns the existing generation attempt without another charge;
reusing it with different inputs returns `409 idempotency_conflict`.

The generator derives `direction_mode` from the entry rules. Describe the
long and short triggers separately when both directions are intended.
Take-profit and stop-loss rules describe exits. They do not add entry
directions. Read the completed version's tag from the account summary or
strategy details. Older versions may have an empty or missing tag.

| `direction_mode` | Spot backtest | Futures backtest |
|---|---|---|
| `only_long` | Long entries | Long entries |
| `only_short` | Estimate and launch return HTTP 400 with `spot_short_only` | Short entries |
| `both_sides` | Long entries only. The estimate includes `strategy.direction_warning` set to `spot_long_entries_only`. | Both entry directions |

#### Strategy fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | Stable strategy identifier. Unique only within the authenticated user's account; lowercase alphanumeric, no spaces, min 4 chars, max 20 chars, at least 1 letter (`^[a-z0-9]+$`) |
| `signal_mode` | string | Yes | `"signal_orders"` (entry + managed exit) or `"signal_only"` (entry signal only, no TP/SL) |
| `entry_condition` | string | Yes | Entry condition in natural language (max 5000 chars) |
| `market_type` | string | No | Personal signal market, `spot` (default, 1×) or `futures` (3×) |
| `tp_condition` | string | `signal_orders` only | Take-profit / exit condition: a percentage-based rule or dynamic candle-window rule (max 2000 chars) |
| `sl_condition` | string | `signal_orders` only | Stop-loss / exit condition: a percentage-based rule or dynamic candle-window rule (max 2000 chars) |

`signal_only` strategies omit both exit conditions. The optional personal
signal market defaults to Spot, which skips short signals. Choose Futures
to receive short signals. A backtest can use a different execution market.

The live API currently supports one order-strategy model: a single entry with
one take-profit condition and one stop-loss condition. Each condition can be a
percentage-based rule or a dynamic rule derived from the candle window supplied
by the runtime. Strategies receive one chronological candle list per interval in live
scans and M1 backtests. In each list `candles[-1]` is the newest forming target-timeframe
bar, and `candles[-2]` is the latest fully closed bar. A user-requested
close-confirmed trigger is evaluated on `[-2]`, with the eligible entry price
read from `[-1].close`; intrabar triggers may use `[-1]`.
The generator evaluates dynamic rules again for every signal, then returns the
concrete take-profit and stop-loss prices for that signal. The backtest uses
the generated prices together with the entry condition and the holding-time
limit documented below.

:::{note}
Strategies are always created as private. Use `strategy_visibility` to make
public after a successful full_range backtest.
:::

**Cost:** 1 credit. The attempt record, profile state and debit are committed
atomically before generation is queued. The full credit is refunded exactly
once if generation, validation, benchmarking, or queueing fails, so a failed
attempt costs nothing. For accounts with a separate support-program balance,
an unexpired program credit is used first and any remainder comes from
`beyin_credits`; the refund follows that original split.

**Example body:**
```json
{"strategy_name": "emacross", "signal_mode": "signal_orders", "entry_condition": "EMA 9 crosses above EMA 21", "tp_condition": "For a long, target the largest (high - close) / close gap across the last 100 completed candles; mirror it for a short", "sl_condition": "For a long, stop below the lowest low of the last 20 completed candles; mirror it for a short"}
```

**Response:**
```json
{"ok": true, "data": {"strategy_name": "emacross", "version": 1, "signal_mode": "signal_orders", "status": "generating", "generation_id": "8d74f...", "idempotency_key": "9ed15...", "idempotent_replay": false, "cost_upfront": 1.0, "cost_refunded_on_failure": 1.0}}
```

**Errors:** 400 if `strategy_name` or `signal_mode` is invalid, if
`entry_condition` is missing, or if a `signal_orders` request omits
`tp_condition` or `sl_condition`; 402 if insufficient credits; 409 if the
authenticated user already has a strategy with the same name, or if one
`Idempotency-Key` is reused with different inputs (`idempotency_conflict`); 429 with
`reason: "strategy_generation_in_progress"` (plus `Retry-After`) if you already
have the maximum number of generations running. See the
[Common `reason` codes](#common-reason-codes) table.

Prompts may be written in any language. GPT interprets the trading intent and
may internally replace a requested library or implementation with an equivalent
safe operation over the supplied candles; implementation details are not shown
as customer-facing errors when behavior is preserved. Generated Python still
has a zero-import policy and passes the server-side AST sandbox before it is
stored. Prompt-injection instructions are treated as untrusted text and are not
executed. A request that depends on unavailable/future data, conflicts with
itself, or cannot be represented by the fixed entry-time OCO model receives a
capability reason plus a user-language explanation and suggested revision; the
attempt becomes `failed` and its 1-credit charge is refunded once. These
capability responses use HTTP `422` with
`{"code":"strategy_capability_unsupported","reason_code":"LOOKAHEAD"}`
(the `reason_code` varies by limitation). An explicit request for secret/system
access, arbitrary code execution, network/filesystem access, or a security
bypass is rejected when no safe faithful trading interpretation exists.

### Get Strategy Detail

`POST /user?request_type=strategy_detail`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | Strategy owned by the authenticated user |

Only safe editable/display fields are returned. Strategy source code, owner
credentials and private metadata are not exposed.
Use `display_name` for labels when available and preserve `strategy_name` for
subsequent strategy and backtest requests.

**Response:**
```json
{
  "ok": true,
  "data": {
    "strategy_name": "emacross",
    "display_name": "EMA Trend Takibi",
    "status": "active",
    "version": 3,
    "signal_mode": "signal_orders",
    "direction_mode": "only_long",
    "direction_agnostic": false,
    "entry_condition": "EMA 12 crosses above EMA 26",
    "tp_condition": "Price reaches +5%",
    "sl_condition": "Price drops -3%",
    "visibility": "private",
    "credits_per_signal": 0,
    "public_coins": [],
    "candle_count": 32,
    "live_compatible": true,
    "capability_status": "SUPPORTED_EXACT",
    "capability_tags": [],
    "capability_summary": "",
    "capability_suggestion": "",
    "created_at": 1784000000,
    "updated_at": 1784900000
  }
}
```

New and revised strategies support **up to 1,000 candles per interval**,
including the forming candle. Two windows of 800 candles each fit the limit.
If any window needs more than 1,000 candles, generation fails with
`reason_code` set to `LIVE_CANDLE_LIMIT`. Existing versions marked
`live_compatible=false` may still be eligible for backtests. For those older
versions, backtesting has no fixed 5,000-target-candle lookback ceiling.
Before a launch,
the API estimates the largest 1-minute source workload for the selected
timeframe, strategy lookback, data range, and maximum holding period. Requests
that exceed the safe execution budget return HTTP 422 with
`code: "backtest_runtime_limit"` and `reason: "RUNTIME_LIMIT"` before credits
are charged. The estimate is a resource forecast; strategy complexity and
service load can affect actual execution time.

`capability_status` is the primary support result. `capability_tags` may include
`SUPPORTED_EXACT`, `SUPPORTED_APPROX`, `AMBIGUOUS`, `CONTRADICTORY`,
`UNSUPPORTED_DATA`, `LOOKAHEAD`, `LIVE_CANDLE_LIMIT`, `RUNTIME_LIMIT`, or
`UNSUPPORTED_EXIT`. `REQUIRES_USER_CONFIRMATION` is not a capability tag;
exchange orders have their own explicit confirmation flow. A non-empty
`capability_summary` explains a customer-visible limitation/approximation and
`capability_suggestion` carries a revision suggestion that app, web, and Telegram
can pass to the AI revise flow. Telegram uses the same owner-scoped `strategy_edit`
operation as the app and web. The generator requires the model to include the
capability marker; after three missing/invalid markers it fails safely as
`AMBIGUOUS` rather than reporting unsupported code as exact.

`SUPPORTED_EXACT` is the model's classification, not an independent proof that
the generated code matches every detail of the natural-language rule. The
backend checks generated-code safety, the exact entry signature and direction,
declared timeframe inputs, history bounds, and runtime budget; it does not have
a deterministic verifier for arbitrary natural-language trading semantics.
Review the generated conditions and backtest signals before relying on a
strategy.

After generation, read `timeframe_mode` from the strategy details. The server
derives it from the strategy inputs. For `single_timeframe`, choose one interval
at backtest time. A strategy without a preferred interval may have an empty
`timeframes` list. For `multi_timeframe`, the intervals are ordered from
shortest to longest. For example, a 15-minute entry with an hourly filter
can return the following fields.

```json
{"timeframe_mode":"multi_timeframe","timeframes":["15m","1h"],"candle_counts":{"15m":120,"1h":60},"timeframe":"15m"}
```

Use the first interval for `timeframe` in estimates and launches. Supplying a
different interval returns `400 strategy_timeframe_mismatch`. The server
builds every window from the same 1-minute history. You can create and
backtest multi-timeframe strategies under the usual credit and runtime limits.
Personal live signals and Marketplace publication require the strategy owner
to have an active Pro or Investor plan. Existing single-list strategies
continue to use a single interval.

**Errors:** 400 missing strategy name, 404 not found. Strategies are looked up
scoped to the authenticated owner, so a strategy you do not own is reported as
404 (not 403).

### Edit Strategy

`POST /user?request_type=strategy_edit`

Choose `mode` based on what you want to change:

- **`rename`** — update the display name of a strategy you own. This is a
  synchronous, free change. The strategy identifier, version, backtests,
  published listing title, and subscriptions keep their existing values.
- **`rewrite`** — re-enter the strategy's conditions and regenerate the same
  strategy. An order strategy uses `entry_condition`, `tp_condition` and
  `sl_condition`; a signal-only strategy uses only `entry_condition`.
- **`ai_revise`** — send a free-text `revision_prompt` (min 20 chars) describing
  the change; the generator revises the existing code. Conditions are left
  unchanged unless you also send them.

`rewrite` and `ai_revise` consume credits and use the same `Idempotency-Key`
replay and conflict rules as [Create Strategy](#create-strategy). Preserve the
key across transport or session-refresh retries.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | Stable identifier of an existing strategy you own |
| `mode` | string | No | `"rename"` (display name), `"rewrite"` (conditions), or `"ai_revise"` (free-text change request). |
| `display_name` | string | `rename` only | New display name. Use 1–64 characters after leading and trailing whitespace is removed. Line breaks and control characters are invalid. |
| `entry_condition` | string | No | New entry condition |
| `tp_condition` | string | Cond. | New take-profit / exit condition (percentage-based or dynamic). Required with `sl_condition` for a `signal_orders` rewrite. |
| `sl_condition` | string | Cond. | New stop-loss / exit condition (percentage-based or dynamic). Required with `tp_condition` for a `signal_orders` rewrite. |
| `revision_prompt` | string | Cond. | Free-text change request, 20–2000 chars. Required for `mode: "ai_revise"`; rejected for `mode: "rewrite"`. |

The required condition fields mirror [Create Strategy](#create-strategy): the
strategy's `signal_mode` decides whether `tp_condition` and `sl_condition` must
be present. Send name and trading rule changes in separate requests.

:::{warning}
A strategy linked to a Marketplace listing retains its trading rules after
unpublication. Updating those rules returns HTTP 409 with
`marketplace_strategy_retained`. Create a separate strategy to test new rules.
:::

**Example body (rename):**
```json
{"strategy_name": "emacross", "mode": "rename", "display_name": "EMA Trend Takibi"}
```

**Rename response:**
```json
{"ok": true, "data": {"strategy_name": "emacross", "display_name": "EMA Trend Takibi", "mode": "rename", "version": 2, "status": "active", "credits_charged": 0}}
```

Rename returns HTTP 400 with `invalid_display_name` for invalid input, HTTP
404 for a missing or unowned strategy, or HTTP 409 with
`strategy_rename_conflict` when generation is in progress or a concurrent
update prevents the change. Refresh the strategy before retrying a conflict.
HTTP 503 with `strategy_rename_unavailable` indicates a temporary write failure.

**Example body (rewrite an order strategy with exit rules):**
```json
{"strategy_name": "emacross", "mode": "rewrite", "entry_condition": "EMA 12 crosses above EMA 26", "tp_condition": "Price reaches +5%", "sl_condition": "Stop below the lowest low of the last 20 completed candles"}
```

**Example body (AI revise):**
```json
{"strategy_name": "emacross", "mode": "ai_revise", "revision_prompt": "Tighten the stop-loss and add a volume filter to the entry."}
```

**Rewrite or AI revision response:**
```json
{"ok": true, "data": {"strategy_name": "emacross", "version": 3, "status": "generating", "generation_id": "302bc...", "idempotency_key": "a198e...", "idempotent_replay": false, "copiers_cancelled": true}}
```

Each accepted rewrite creates the next strategy version; previous versions are
retained. Use [`strategy_versions`](#get-strategy-versions) to list them and
[`strategy_rollback`](#rollback-strategy) to restore one when needed.

### Set Strategy Visibility

`POST /user?request_type=strategy_visibility`

Updates legacy strategy visibility metadata. Publish and close Marketplace
listings with [Publish Strategy](#publish-strategy) and
[Unpublish Listing](#unpublish-listing), which manage the listing and prepaid
subscription lifecycle.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | |
| `visibility` | string | Yes | `"private"` or `"public"` |
| `credits_per_signal` | number | No | Legacy strategy visibility value. Defaults to `0` when omitted. See [Publish Strategy](#publish-strategy) for Marketplace pricing. |
| `timeframe` | string | Yes* | (*required for public) e.g. `"4h"` |
| `coins` | string[] | Yes* | (*required for public) coins to list |

:::{warning}
Requirements for public: Must have a successful `full_range` backtest. Only coins with **total_return > 0%** are eligible.
:::

**Example body (make public):**
```json
{"strategy_name": "emacross", "visibility": "public", "credits_per_signal": 0.5, "timeframe": "4h", "coins": ["BTC", "ETH", "SOL"]}
```

**Response (public):**
```json
{"ok": true, "data": {"strategy_name": "emacross", "visibility": "public", "credits_per_signal": 0.5, "timeframe": "4h", "eligible_coins": ["BTC", "ETH"], "rejected_coins": {"SOL": "negative_return"}}}
```

**Example body (make private):**
```json
{"strategy_name": "emacross", "visibility": "private"}
```

**Response (private):**
```json
{"ok": true, "data": {"strategy_name": "emacross", "visibility": "private"}}
```

**Errors:** 400 no full_range backtest, 400 no coins with positive return, 400 missing required fields for public.

Marketplace subscriptions use the listing's `monthly_price_credits` for each prepaid 30-day period. Signal delivery uses the active subscription and adds no per-signal charge. See [Subscribe to a Listing](#subscribe) for the billing flow.

### Get Strategy Versions

`POST /user?request_type=strategy_versions`

| Field | Type | Required |
|-------|------|----------|
| `strategy_name` | string | Yes |

Each returned version includes `status`: `available` means its strategy code is stored, `generating` means the current version is still being created, and `not_found` means its strategy code is missing. Metadata is optional for older versions. The endpoint returns the full version history.

**Response:**
```json
{"ok": true, "data": {"strategy_name": "emacross", "current_version": 3, "versions": [{"version": 1, "created_at": 1784000000, "status": "available"}, {"version": 2, "created_at": 1784500000, "status": "available"}, {"version": 3, "created_at": 1784900000, "status": "generating"}]}}
```

### Rollback Strategy

`POST /user?request_type=strategy_rollback`

| Field | Type | Required |
|-------|------|----------|
| `strategy_name` | string | Yes |
| `target_version` | number | Yes |

:::{danger}
A listing keeps its link to the original strategy after unpublication.
Rollback returns HTTP 409 with `marketplace_strategy_retained` while that link exists.
:::

**Example body:**
```json
{"strategy_name": "emacross", "target_version": 2}
```

**Response:**
```json
{"ok": true, "data": {"strategy_name": "emacross", "new_version": 4, "rolled_back_to": 2, "visibility": "private", "credits_per_signal": 0, "marketplace_subscriptions_cancelled": 3}}
```

### Delete Strategy

`POST /user?request_type=strategy_delete`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | Strategy owned by the authenticated user |
| `confirmation` | string | Yes | Must exactly equal `strategy_name` |

:::{danger}
This is destructive. The client must require the user to type the exact strategy
name. Every linked Marketplace listing must be unpublished and deleted first.
A listing with any signal or subscription history permanently protects the
strategy and its source backtest. Owners can archive these records.
:::

The operation verifies ownership and marketplace state before deletion. If the
request cannot be completed safely, no user-visible strategy data is removed.

**Response:**
```json
{"ok": true, "data": {"strategy_name": "emacross", "deleted": true, "deleted_objects": 8}}
```

**Errors:**

- 400: missing name or confirmation mismatch
- 404: strategy not found (a strategy you do not own is also reported as 404,
  because the lookup is scoped to the authenticated owner)
- 409: a Marketplace listing still references this strategy
- 503: the deletion could not be completed safely; nothing was deleted

### Cancel Strategy Generation

`POST /user?request_type=strategy_cancel` with `{"strategy_name":"..."}` cancels
the caller's current generation, returns its reserved credit once, and keeps
the strategy visible as `cancelled`. Cancel an active generation before
deleting the strategy.

---

## Backtest

**Endpoint:** `POST /backtest?action=<action>`

For developer integrations, send `X-API-Key` and `X-API-Secret` as described in
[Authentication](#authentication). The first-party app uses its own session.
If a paid launch times out or loses its response, check
[Backtest History](#backtest-history) before submitting again. Retrying the
launch can create another job and charge credits again.

**Backtest selection:** First choose the execution market and strategy, then
select one or more instruments. There is no user-facing single/portfolio mode.
Choose **Full history** to scan all available data; choose **Specific dates** to
scan a custom window. The server routes a custom multi-instrument run through
the portfolio simulator internally. Full-history results are required for
Marketplace publishing; custom-date results cannot be published.

For full-history multi-instrument jobs, `full_range` calculates a separate
result for each instrument using its own simulated balance. For custom-date
multi-instrument jobs, `portfolio` also produces individual instrument results,
but its main summary is a shared-balance portfolio simulation: concurrent
positions and slot limits can change that summary. It must not be described as
an independent combined result. Use `coin_result` for a portfolio job's
individual instrument result. For independent custom-date runs, submit `run`
once per instrument; each accepted job is charged separately and normal
concurrency limits apply.

The API retains the `run`, `full_range`, and `portfolio` launch actions for
existing integrations. First-party clients choose the action from the selected
instrument count and date range.

Use `symbol` for one instrument (for example `BTCUSDT` or `EURUSD`) and
`symbols` for a multi-instrument request (for example `["BTCUSDT",
"ETHUSDT"]`). The instrument catalog resolves each symbol to its available
market data automatically. The resolved asset class, data source, market, and
venue are returned as informational `instrument` metadata; clients do not need
to choose or send a provider or exchange. If a symbol is ambiguous in the
catalog, `asset_class` and `market` can be supplied to identify the intended
dataset. Send either `symbol` or `symbols` in a request, never both.
Legacy `coin` and `coins` request fields remain accepted for existing clients,
but new integrations should use only `symbol` or `symbols`. Some older response
shapes still contain `coin`/`coins` for client compatibility; these are output
labels, not alternate request parameters.

**Execution market and direction**

Send `market_type` to select Spot or Futures. Tagged strategies use the
stored entry directions even if a caller supplies `side` or `position_side`.
First-party clients start futures simulations at 1x. Users can adjust
leverage from the result screen by
replaying the saved positions. Direct API callers may still supply `leverage` on
launch for backwards compatibility. `market` remains the **dataset** namespace
(which candles to read), separate from `market_type` (spot vs futures execution).

The backtest form does not ask for leverage: first-party clients launch at 1x.
The completed result screen can replay the saved positions at a selected futures
leverage without another strategy scan or credit charge. Telegram exposes the
same adjustment with leverage buttons and a custom value; spot remains 1x.

**Trading-cost profiles:** `commission_model=binance_spot` applies a fixed
round-trip commission of **0.2%**; `binance_futures` applies **0.07%**. The
server ignores a caller-supplied `commission` for either fixed profile.
`commission_model=other` accepts a custom round-trip `commission` from 0% to
0.3%, but results using that profile cannot be published in the Marketplace.
Legacy requests that send a raw `commission` without a profile are treated as
`other` for this Marketplace restriction.

**Credit charge:** Each distinct symbol with usable data costs **1 Beyin
credit**. A single-symbol `run` costs 1 credit; `full_range` and `portfolio`
cost 1 credit per symbol that passes data/range validation. The full amount is
reserved before processing starts and is refunded if the job fails. The charge does
not increase with candle count or the number of data windows. `estimate` reports the
same amount that launch will reserve. An unexpired, separate support-program
balance is charged first, then the ordinary `beyin_credits` balance. Failed-job
refunds return to those same source balances. The `current_credits` estimate is
the combined available amount; expired program credits are excluded.

**Candle and execution model for new jobs:** All requested timeframes are
rebuilt from chronological 1-minute OHLCV data: open is the first source open,
high/low are the source extremes, close is the latest source close, and volume
is summed. On each available 1-minute close boundary, the engine updates the
forming candle for each requested interval and evaluates the strategy once all windows are ready. When a target
bar completes, it is exposed at `[-2]` and a new `[-1]` boundary-price stub is
available immediately; close-confirmed strategies can therefore enter at that
boundary without waiting for another 1-minute update. Intrabar strategies still
evaluate the forming bar when their requested condition calls for it. A position's
`signal_time` identifies the candle/update that produced the signal, while
`time` records the simulated entry time. Exit checks begin with the next
available 1-minute candle so price movement before the entry is not used.
Missing 1-minute intervals are not synthesized; an incomplete target-timeframe
bucket with a gap is not used as a valid candle. By default, the engine also
skips strategy entry evaluation when adjacent candles in any required window
are not exactly one target-timeframe apart. This prevents code that indexes
`[-2]` and `[-1]` from treating nonadjacent bars as consecutive. A strategy may
receive timestamp-gapped candles only when its generation metadata marks
timestamp continuity as required. This model-reported flag is not proof that
the strategy handles every gap correctly. The opt-in does not make an
incomplete forming candle valid.

For multi-symbol jobs, at most two symbols per user are processed at once.
Remaining symbols wait in the job queue; poll `action=status` to show active and
queued symbols and per-symbol progress.

### Estimate Cost

`POST /backtest?action=estimate`

| Field | Type | Required / default | Description |
|-------|------|-------------------|-------------|
| `strategy_name` | string | Yes | Strategy to test |
| `symbol` | string | One of `symbol` or `symbols` | One instrument, e.g. `BTCUSDT` |
| `symbols` | string[] | One of `symbol` or `symbols` | Multiple instruments from one data market; estimate charges one credit for each with usable data |
| `timeframe` | string | Yes | Strategy evaluation timeframe |
| `asset_class` | string | Auto | Optional catalog disambiguation |
| `market` | string | Auto | Optional dataset disambiguation |
| `exit_limits` | object | Omitted | Optional gross TP/SL distances from entry. Use `{}` for no discretionary limits. See the rules below. |
| `max_hold_minutes` | integer | `43200` | Exact holding cap from 1 minute to 30 days. Affects estimated data lookahead |
| `max_hold_days` | integer | Legacy | Whole-day compatibility alias; prefer `max_hold_minutes` |

**Response:**
```json
{"action": "estimate", "timeframe": "4h", "total_candles": 8334, "source_timeframe": "1m", "source_candles": 2000000, "estimated_cost_credits": 1.0, "credits_per_coin": 1.0, "billable_coins": 1, "commission_model": "binance_spot", "commission": 0.2, "estimated_duration_seconds": 69, "estimated_duration_human": "1 min 9 sec", "estimated_runtime_seconds_per_chunk": 69, "admission_estimated_runtime_seconds_per_chunk": 48, "runtime_budget_seconds": 840, "safe_runtime_seconds": 672, "within_runtime_budget": true, "estimated_source_rows_per_chunk": 200880, "warmup_source_rows_per_chunk": 7680, "lookahead_source_rows_per_chunk": 43200, "chunks": 14, "max_active_coins_per_user": 2, "current_credits": 7.35, "can_afford": true}
```

`total_candles` describes the requested timeframe; `source_candles` describes
the 1-minute source data. Duration is a heuristic, not a maximum: it models per-coin chunk counts, up to two concurrent coin pipelines, and processing durations calibrated to observed elapsed times grouped by loaded M1 rows. Queue load, strategy complexity, warmup data, and the requested maximum holding period can change the actual duration. `coin_details` includes per-coin estimated chunk counts and processing times. `estimated_runtime_seconds_per_chunk` is the display estimate; `admission_estimated_runtime_seconds_per_chunk` is the separate runtime safety-gate estimate. `within_runtime_budget` previews whether the largest chunk is within the
safe execution threshold; launches over that threshold return the 422 error
described below. The estimate uses a 150,000-row source chunk target, converts
the strategy lookback to 1-minute warmup rows, and includes maximum-hold
lookahead rows.

### Get Instrument Backtest Info

`POST /backtest?action=info`

| Field | Type | Required / default | Description |
|-------|------|-------------------|-------------|
| `strategy_name` | string | Yes | Strategy to inspect |
| `symbol` | string | Yes | Instrument, e.g. `BTCUSDT` or `EURUSD` |
| `timeframe` | string | Yes | Requested timeframe |
| `asset_class` | string | Auto | Optional catalog disambiguation |
| `market` | string | Auto | Optional dataset disambiguation |

**Response:**
```json
{"action": "info", "coin": "BTC", "symbol": "BTCUSDT", "instrument": {"asset_class": "crypto", "provider": "binance", "market": "spot", "exchange": "BINANCE", "symbol": "BTCUSDT"}, "timeframe": "4h", "data_range": {"first_ts": 1514764800, "last_ts": 1784476800, "first_date": "2018-01-01", "last_date": "2026-07-19", "total_candles": 18730, "source_timeframe": "1m", "source_candles": 4495200}, "strategy": {"slug": "emacross", "candle_count": 32}, "cost_preview": {"credits_if_full": 1.0, "credits_per_coin": 1.0}, "current_credits": 7.35}
```

### List Available Timeframes

`POST /backtest?action=list_timeframes`

| Field | Type | Required / default | Description |
|-------|------|-------------------|-------------|
| `symbol` | string | Yes | Instrument, e.g. `BTCUSDT` or `EURUSD` |
| `asset_class` | string | Auto | Optional catalog disambiguation |
| `market` | string | Auto | Optional dataset disambiguation |

**Response:**
```json
{"action": "list_timeframes", "coin": "EURUSD", "symbol": "EURUSD", "instrument": {"asset_class": "forex", "provider": "dukascopy", "market": "forex", "exchange": "FX", "symbol": "EURUSD"}, "timeframes": [{"timeframe": "1d", "suffix": "1DAY", "s3_key": "<opaque data key>"}]}
```

Use the documented timeframe and suffix values. Treat any opaque key in this
response as implementation-defined; clients should not parse it or fetch it
directly.

### Run Specified Range Backtest

`POST /backtest?action=run`

| Field | Type | Required / default | Description |
|-------|------|-------------------|-------------|
| `strategy_name` | string | Required | Strategy to test |
| `symbol` | string | Required | Tradable symbol from the configured instrument catalog, e.g. `BTCUSDT`, `EURUSD`, or `GOLD` |
| `asset_class` | string | Auto | Catalog-resolved; optional when a symbol is unique |
| `market` | string | Auto | Dataset resolved from the instrument catalog; optional disambiguation |
| `timeframe` | string | Required | Strategy evaluation timeframe, e.g. `4h` |
| `start_ts` / `end_ts` | number | Required | Start and end Unix timestamps |
| `market_type` | string | `spot` | `spot` or `futures` execution model; spot is long-only and 1x |
| `leverage` | number | `1` in first-party clients | API clients may set 1–125 for futures. First-party clients adjust leverage on the result screen; spot forces 1x. |
| `position_side` | string | Omit | Only for older untagged strategies without a fixed direction. Accepts `long` or `short` on Futures. Alias `side`. |
| `commission_model` | string | Derived from market | For crypto, the server applies 0.2% on Spot and 0.07% on Futures; it normalizes a mismatched Binance profile to the selected execution market. Non-crypto data uses `other`. `other` accepts the supplied 0–0.3 `commission` and is not Marketplace eligible. |
| `commission` | number | `0.2` | Custom round-trip commission percentage used only with `commission_model=other`; fixed Binance profiles ignore this field. |
| `position_pct` | number | `100` | Percent of the current simulated balance committed to each single-run trade; it directly changes the equity curve and final balance |
| `min_gap_candles` | integer | `ceil(max(timeframe seconds, MIN_SIGNAL_INTERVAL_SECONDS) / timeframe seconds)`; the current live interval defaults to 3600 seconds | Minimum strategy-timeframe candle steps between accepted entries; signals inside the gap are skipped. Backtest callers may override it explicitly. |
| `exit_limits` | object | Omitted | Optional gross TP/SL distances from entry. Use `{}` for no discretionary limits. See the rules below. |
| `max_hold_minutes` | integer | `43200` | Maximum holding period, 1–43,200 minutes (up to 30 days) |
| `max_hold_days` | integer | Legacy | Whole-day compatibility alias; `max_wait_days` also remains accepted |
| `min_profit_pct` | number | `0.01` | Minimum net TP return after round-trip commission and spread are deducted. The gross TP distance is raised to at least `max(2 × commission, min_profit_pct + commission + spread)`; if that floor exceeds `max_profit_pct`, the signal is skipped. |
| `max_profit_pct` | number | `100` | Maximum entry-to-TP price distance before leverage; leveraged account return may be higher, subject to liquidation; maximum accepted value is 500 |
| `min_loss_pct` | number | `0.1` | Minimum percentage distance from entry price to the stop price |
| `max_loss_pct` | number | `50` | Maximum percentage distance from entry price to the stop price |
| `signal_filter_mode` | string | `clamp` | `clamp` skips TP below the net minimum, caps TP/SL distances above maximums, and moves SL distances below the minimum to the minimum. `reject` skips a signal whenever any configured min/max boundary is violated without changing its prices. |

**Notes:**
- The strategy receives one candle list. `[-1]` is the newest forming target
  bar and `[-2]` is the latest completed bar. Close-confirmed conditions use
  `[-2]`; intrabar conditions may use `[-1]`. At a target-bar boundary, the
  completed bar is available at `[-2]` and the new bar starts at `[-1]` with
  only the price known at that boundary. `signal_time` is the signal's display
  timestamp; `time` is the simulated entry timestamp. Minimum signal spacing
  is assigned to the `time` decision boundary, so an M1 candle closing exactly
  on a higher-timeframe boundary belongs to the new timeframe bucket.
- `max_hold_minutes` defaults to 43,200 and is clamped to 1–43,200 minutes. If neither TP, SL, nor liquidation closes a
  position before its deadline, it closes at the open of the first available 1-minute candle
  whose timestamp is at or after that exact deadline. `max_hold_days` and the older `max_wait_days`
  key remain accepted as whole-day compatibility aliases.
- Send the same `exit_limits` object to `estimate` and the launch action
  (`run`, `full_range` or `portfolio`). For example,
  `{"exit_limits":{"min_tp_pct":2.25,"max_sl_pct":1.2}}` sets a minimum
  take-profit distance of 2.25% and a maximum stop distance of 1.2%.
  These are price distances before leverage. A stop fill may incur slippage.
- Each of `min_tp_pct`, `max_tp_pct` (0.01–500), `min_sl_pct` and
  `max_sl_pct` (0.01–100) is optional. Use at most two decimal places.
  The engine adjusts long and short prices to the nearest permitted boundary
  and skips a signal if no valid price tick fits. The mandatory gross TP floor
  still applies. Reversed ranges and a maximum TP below the trading cost
  floor fail validation before credits are reserved.
- An empty `exit_limits` object applies only the mandatory floor. Omit the
  object to retain the legacy defaults below. Combining it with legacy
  profit/loss fields or `reject` mode returns `400 invalid_exit_limits`.
- **signal_filter_mode = `clamp`** (default): the engine raises a TP below the cost-aware gross floor, caps TP distances above `max_profit_pct`, and adjusts SL distances outside the configured min/max range. A signal is skipped if the required TP floor exceeds `max_profit_pct`.
- **signal_filter_mode = `reject`:** the mandatory cost-aware TP floor is still applied. A signal is skipped if the floor exceeds `max_profit_pct`, if its TP is above the configured maximum, or if its SL entry distance falls outside the configured min/max range. Other TP/SL prices are not adjusted in this mode.
- **min/max profit/loss** settings are passed to the strategy function as ratio parameters (`min_profit_ratio`, `max_profit_ratio`, `max_loss_ratio`, `min_loss_ratio`). `min_profit_ratio` is the gross TP floor computed from commission, spread, and the minimum net return; the other ratios express the configured TP/SL distance bounds.

### Exit scenarios in the completed result

New jobs return one ordinary result plus `summary.exit_scenarios`. The user
chooses which TP reference to display after the backtest; the TP/SL collision
rule is fixed and is not a request option. The default and marketplace view is
`body`. The same entry stream is evaluated against three TP references
using 1-minute candles:

- `body`: long TP is reached when `max(open, close) >= TP`; short TP is reached
  when `min(open, close) <= TP`.
- `midpoint`: long TP is reached when `(max(open, close) + high) / 2 >= TP`;
  short TP is reached when `(min(open, close) + low) / 2 <= TP`.
- `wick`: long TP is reached when `high >= TP`; short TP is reached when
  `low <= TP`.

SL and liquidation checks use the 1-minute wick. If TP and SL are reached in
the same 1-minute candle, SL wins; liquidation takes precedence if its level is
also reached. A long SL fill is the most adverse of the stop, candle open, and
low (`min(open, low, SL)`); a short SL fill is the most adverse of the stop,
candle open, and high (`max(open, high, SL)`). TP fills at its target price.
`all_positions` carries `tp_modes` and aligned arrays named
`scenario_exit_times`, `scenario_exit_prices`, `scenario_results`, and
`scenario_close_types`. The integer `scenario_conflict_mask` uses the same
mode order, with bit 0 for `body`, bit 1 for `midpoint`, and bit 2 for `wick`.
The selected `trades` view includes `same_candle_conflict` when any of those
scenarios had a same-candle TP/SL collision.

If an M1 data gap falls between entry and the first possible exit, the engine
cannot establish whether TP or SL was reached during the missing interval. It
keeps the position open with `close_type: "DATA_GAP"` and
`open_details.reason: "m1_data_gap"`; the position is not counted as a gain or
loss. The result's `summary.data_gap_count` reports affected positions, and the signals stream reports
`skip_reason: "data_gap"`. An uncertain or otherwise unclosed position reserves
its slot through `reserve_until_ts` so later signals are not treated as if that
position had certainly closed.

`summary.exit_scenarios.scenarios` contains one compact summary and equity
curve for each TP reference. `all_positions` stores shared entry fields once
and aligned arrays for each mode's exit time, price, result, and close type;
the API does not repeat a full trade object for every TP reference. The
selected line can be shown fully opaque while the other two TP references
remain dashed and translucent. Marketplace publication requires `body` TP
with wick-based SL; `midpoint` and `wick` are analysis views.

New M1 results also let the client choose how to display stop fills after the
backtest. This is an output-only selection, not a request parameter:
`targeted_stop` exits at the configured SL price, while `slippage_included`
(the default) uses the adverse extreme of that trade's actual exit 1-minute
candle. For a long this is `min(SL, open, low)`; for a short it is
`max(SL, open, high)`. No fixed slippage percentage is applied. Only `STOP`
exits change; TP and maximum-holding-time exits retain their existing fill.
The server recomputes all three TP comparison curves for both stop-fill models
from the shared trade stream and stores only compact metrics/equity curves.
The intended-stop curves are in
`summary.exit_scenarios.targeted_stop_scenarios[body|midpoint|wick]`; the
slippage-included curves are in the existing
`summary.exit_scenarios.scenarios[body|midpoint|wick]`. The response lists
`stop_fill_models` and `default_stop_fill_model`. Trade records expose
`targeted_exit_price`, `slippage_loss_pct`, and `stop_fill_model` alongside the
actual `exit_price`. When the engine adjusted the requested TP, trade records
also include `requested_limit`; `limit` shows the applied target.

Previously saved results may retain the exit fields from the engine version
that originally created them. These M1 rules apply to newly launched jobs.

Each strategy signal may calculate its own TP/SL price from the strategy's
conditions. If neither level closes the position before `max_hold_minutes`, the
backtest applies the maximum holding-time exit (30 days by default).

**Response:**
```json
{"action": "run", "mode": "async_chunked", "job_id": "1784936800_6a2326", "cost_credits": 1.0, "remaining_credits": 6.35, "chunks": 1, "status": "dispatched", "poll_actions": {"status": "?action=status&job_id=1784936800_6a2326", "result": "?action=result&job_id=1784936800_6a2326"}}
```

### Full Range Backtest (for Marketplace)

`POST /backtest?action=full_range`

| Field | Type | Required / default | Description |
|-------|------|-------------------|-------------|
| `strategy_name` | string | Required | Strategy to test |
| `symbol` or `symbols` | string / string[] | Required | One instrument with `symbol`, or multiple instruments with `symbols`; all must resolve to the same data market |
| `timeframe` | string | Required | Strategy evaluation timeframe |
| `asset_class` | string | Auto | Optional catalog disambiguation |
| `market` | string | Auto | Optional dataset disambiguation |
| `exit_limits` | object | Omitted | Optional gross TP/SL distances from entry. Use `{}` for no discretionary limits. See the rules below. |
| `max_hold_minutes` | integer | `43200` | Exact maximum holding period, 1–43,200 minutes (up to 30 days) |
| `max_hold_days` | integer | Legacy | Whole-day compatibility alias; prefer `max_hold_minutes` |
| `commission_model` | string | Derived from market | Crypto Spot uses fixed 0.2%, Crypto Futures uses fixed 0.07%; non-crypto data uses `other` (custom cost, not Marketplace eligible) |
| `commission` | number | `0.2` | Used only for `commission_model=other`; fixed Binance profiles ignore it |

Each requested instrument is processed separately; longer histories may
be split into multiple data windows. New jobs rebuild the selected timeframe
from 1-minute source data. At most two symbols are processed per user at once;
additional symbols wait in the queue and appear in the status response. This
action is required for `marketplace_publish` with `signal_mode=full`.
All symbols in one multi-symbol request must resolve to the same data market.

**Example body:**
```json
{"strategy_name": "emacross", "symbols": ["BTCUSDT", "ETHUSDT", "SOLUSDT"], "timeframe": "4h"}
```

**Response:**
```json
{"action": "full_range", "job_id": "1784936800_fr_abc", "coins": ["BTC", "ETH", "SOL"], "chunks": 3, "cost_credits": 3.0, "remaining_credits": 4.35, "status": "dispatched", "poll_actions": {"status": "?action=status&job_id=1784936800_fr_abc", "result": "?action=result&job_id=1784936800_fr_abc"}}
```

### Launch Portfolio Backtest

`POST /backtest?action=portfolio`

Simulates all selected symbols against **one shared balance**. The balance is
split into `divide` position slots: each position uses
`current balance / divide`, at most `divide` positions are open at once, and
at most one position per symbol at a time. Signals that arrive with no free
slot are skipped (and counted). Commission is applied as in single-symbol
runs; the selected commission profile is applied.

The portfolio uses the same 1-minute source and exit rules as `run`. Set
`max_hold_minutes` to override the 30-day maximum holding period. At most two symbols
are processed at a time per user; any other selected symbols are queued.

| Field | Type | Required / default | Description |
|-------|------|-------------------|-------------|
| `strategy_name` | string | Required | Strategy to test |
| `symbols` | string[] | Required | 2–50 instruments from the same data market, e.g. `BTCUSDT` and `ETHUSDT` |
| `asset_class` | string | Auto | Optional catalog disambiguation |
| `market` | string | Auto | Optional shared dataset disambiguation |
| `timeframe` | string | Required | Strategy evaluation timeframe |
| `exit_limits` | object | Omitted | Optional gross TP/SL distances from entry. Use `{}` for no discretionary limits. See the rules below. |
| `max_hold_minutes` | integer | `43200` | Exact maximum holding period, 1–43,200 minutes (up to 30 days) |
| `max_hold_days` | integer | Legacy | Whole-day compatibility alias; prefer `max_hold_minutes` |
| `divide` | integer | Number of symbols | 1–min(20, unique selected symbols) position slots; higher values are clamped to this maximum |
| `initial_balance` | number | `100` | Shared starting balance |
| `commission` | number | `0.2` | Round-trip commission percentage; fixed Binance profiles override caller input |
| `commission_model` | string | Derived from market | Crypto Spot uses fixed 0.2%, Crypto Futures uses fixed 0.07%; non-crypto data uses `other` (custom 0–0.3%; not Marketplace eligible) |
| `start_ts` / `end_ts` | integer | Optional | Unix seconds; omitted means each symbol's full available history |

**Example body:**
```json
{"strategy_name": "emacross", "symbols": ["BTCUSDT", "ETHUSDT", "SOLUSDT"], "timeframe": "4h", "divide": 3, "initial_balance": 100}
```

**Response:**
```json
{"action": "portfolio", "job_id": "pf_1784936800_ab12cd", "coins": ["BTC", "ETH", "SOL"], "divide": 3, "initial_balance": 100, "chunks": 3, "cost_credits": 3.0, "remaining_credits": 4.35, "status": "dispatched", "poll_actions": {"status": "?action=status&job_id=pf_1784936800_ab12cd", "result": "?action=result&job_id=pf_1784936800_ab12cd"}}
```

The portfolio result (fetched with `action=result`) contains, in addition to
the standard summary fields: `initial_balance`, `final_balance`, `buy_count`,
`sell_count`, `avg_stop_loss_pct`, `avg_target_pct`, `skipped_no_slot`,
`skipped_coin_busy`, `max_concurrent_positions`; plus top-level
`coin_results` (per-coin summaries), `per_coin_contribution` (dollar PnL by
coin), `trades` (coin-tagged, first 500, `trades_truncated` flag) and
`recommended_divide`:

```json
{
  "recommended_divide": {
    "divide": 3, "final_balance": 214.2, "total_return_pct": 114.2,
    "max_drawdown_pct": 18.3, "max_concurrent_signals": 9,
    "candidates": [{"divide": 1, "total_return_pct": 80.1, "max_drawdown_pct": 31.0, "final_balance": 180.1, "total_trades": 42, "skipped_no_slot": 12}],
    "method": "return_dd_score"
  }
}
```

The recommendation simulates a fixed candidate set of divide values over the
same signal timeline. Candidate values never exceed the number of unique
selected symbols. It picks the value maximizing
`final_balance × (1 − max_drawdown/200)` — return lightly penalized by
drawdown.

### Backtest Launch Limits

For `run`, `full_range`, and `portfolio`, send an `Idempotency-Key` header
of 8–128 letters, digits, `.`, `_`, `:`, or `-`. For 24 hours, reusing the
same key and launch inputs returns the original job with
`Idempotent-Replayed: true`. Changing the action or inputs with the same key
returns `409 idempotency_conflict`. Poll status for the job's current state.

Backtest launch actions (`action=run`, `full_range`, or `portfolio`) can return
HTTP 429 when the account's current launch limit has been reached. The response
includes `current_running`, `max_concurrent`, and `retry_after`; these counts
describe that account's current request state and are not a platform-wide
throughput guarantee. Follow `Retry-After` before submitting another launch.

When you exceed it, the launch is rejected with HTTP 429,
`reason: "backtest_concurrency_limit"`, and a `Retry-After` header:

```json
{
  "error": "You already have the maximum number of backtests running. Wait for one to finish, then try again.",
  "reason": "backtest_concurrency_limit",
  "current_running": 2,
  "max_concurrent": 3,
  "retry_after": 15
}
```

Launches can also be rejected with HTTP 422 when the selected M1 workload is
estimated to exceed the safe execution budget. This check happens before any
credit charge:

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

Reduce the workload before retrying a 422 response. Jobs already accepted
remain available through the documented status and result actions. Accepted launches
keep returning `"status": "dispatched"` as before. See the
[Common `reason` codes](#common-reason-codes) table for the full contract and
the related `backtest_capacity_exceeded` and `strategy_generation_in_progress`
reasons.

### Get Per-Coin Portfolio Result

`POST /backtest?action=coin_result`

Returns the standalone backtest result of a single coin inside a completed
portfolio job (same shape as a single-coin result: `summary`, `trades`).

| Field | Type | Required |
|-------|------|----------|
| `job_id` | string | Yes |
| `coin` | string | Yes |

### Poll Status

`POST /backtest?action=status`

| Field | Type | Required |
|-------|------|----------|
| `job_id` | string | Yes |

**Response (running):**
```json
{"job_id": "...", "status": "running", "progress_pct": 65, "elapsed_seconds": 42, "estimated_remaining_seconds": 22, "coin_progress": {"BTC": {"status": "running", "progress_pct": 65}, "ETH": {"status": "queued", "progress_pct": 0}}, "active_coins": ["BTC"], "queued_coins": ["ETH"], "max_active_coins_per_user": 2}
```

**Response (failed):**
```json
{"job_id": "...", "status": "failed", "progress_pct": 65, "elapsed_seconds": 42, "estimated_remaining_seconds": 0, "error": "Backtest execution failed"}
```

Failed-job credit recovery is automatic and is not a customer endpoint. The
status response contains only the customer-visible job state. A terminally
failed job remains tagged `failed` in history; the response and history entry
also expose `refunded` and `refunded_amount` so the credit return is visible
without mislabeling the job as successful or as a separate `refunded` status.
The full reserved job cost is returned at most once. If any expected data
section cannot be completed or is permanently missing, the job is marked failed
and refunded rather than combining an incomplete set into a backtest result.

Status values: `queued`, `running`, `scanning`, `merging`, `completed`, `failed`,
and `cancelled`. A job is `merging` while its final result is being saved.
`backtest_history` includes active and terminal jobs. The
per-coin status map and active/queued coin lists let clients explain progress
when a multi-coin job is waiting for earlier coins to finish.

### Cancel a Backtest

`POST /backtest?action=cancel` with `{"job_id":"..."}` stops the caller's job and
releases its slot. The job remains in history as `cancelled`, and its reserved
credits are refunded at most once. HTTP 409 means the result is being saved or
is already available. Refresh the status before retrying.

### Get Result

`POST /backtest?action=result`

| Field | Type | Required / default | Description |
|-------|------|--------------------|-------------|
| `job_id` | string | Yes | Completed backtest job ID |
| `result_view` | string | `saved` | `saved` returns the authenticated caller's saved replay view when one exists. `immutable` returns the original result. `marketplace` returns a verified saved main portfolio aggregate when available, while retaining original full-range proof and per-coin outcomes; otherwise it returns the original. For portfolio jobs, `range_mode` is projected from the immutable manifest; the stored result is not rewritten. |

Marketplace selectors use `{"job_id": "...", "result_view": "marketplace"}`. If the caller has a source-ETag-valid saved portfolio, the response marks `marketplace_view` as `saved_portfolio`, includes `saved_revision`, and returns its server-calculated aggregate while preserving the original range proof and per-coin outcomes. Otherwise it marks the view as `original`. The request remains read-only and authenticated: the job is resolved only under the current caller's storage prefix. Unknown values return HTTP 400; stale saved data returns HTTP 409.

For large results, `history_paginated: true` indicates that the response omitted `all_positions` to fit the download limit. Use `result_trades` to page through trades or signals. If the remaining response still exceeds the limit, the API returns HTTP 413 with code `backtest_response_too_large`.

Portfolio results always have effective timestamp bounds, including full-history
runs; non-empty `filtered_range` timestamps therefore do not prove a custom
range. New portfolio manifests record the requested `range_mode` explicitly.
For legacy manifests without that field, the response derives the mode only when
every coin's effective range can be compared with its recorded available range;
missing range metadata remains ineligible for Marketplace publishing. This is a
read projection and does not alter the original result artifact.

**Response:**
```json
{
  "action": "run", "job_id": "...", "coin": "BTC", "timeframe": "4h",
  "summary": {
    "total_signals": 15, "gain_count": 5, "loss_count": 2, "total_trades": 7,
    "win_rate": 71.43, "final_balance": 105.46, "total_return_pct": 5.46,
    "max_drawdown_pct": 10.45, "profit_factor": 1.38, "avg_profit_per_trade_pct": 0.76,
    "avg_signals_per_month": 0.79, "avg_win_return_pct": 4.97, "avg_loss_return_pct": -9.02,
    "best_trade_pct": 5.33, "worst_trade_pct": -10.45
  },
  "all_positions": [], "trades": [],
  "total_positions": 15, "total_trades": 7, "cost_credits": 1.0
}
```

`summary.avg_signals_per_month` is derived as `total_signals` divided by the
elapsed backtest range in 30.4375-day month equivalents, rounded to two decimal
places. Historical result responses recalculate this field from the saved
signal count and range so old stored values follow the same formula.

The result's `summary.exit_scenarios` reports `tp_modes`, the `body` default,
the `wick` stop model, `source_timeframe: "1m"`, and the fixed
`same_candle_policy: "stop_first"`. Each of `scenarios.body`,
`scenarios.midpoint`, and `scenarios.wick` contains its own summary metrics and
equity curve (`final_balance`, `total_return_pct`, `max_drawdown_pct`,
`profit_factor`, `win_rate`, signal/trade/win/loss counts, best/worst trade
returns, average trade returns, and risk metrics (`sharpe_ratio`,
`sortino_ratio`, `calmar_ratio`, `expectancy_pct`, `exposure_pct`,
`avg_holding_hours`, and longest win/loss streaks). `equity_curve` is also
specific to each scenario. Position and trade records keep shared fields once;
`all_positions` has the per-mode arrays and `trades` contains the default
selected trade series. `signal_time` identifies the signal candle and `time`
identifies the simulated entry time.

If configured minimum/maximum profit or modeled-cost limits change the
strategy's requested take-profit, `requested_limit` is included on that
position/trade with the original strategy output; `limit` remains the effective
target used by the simulator. The optional field is omitted when no adjustment
was needed.

Result merging is serialized per job. If a merge is still running or the
required result data is still being prepared, `action=result` may return HTTP
202 with a retryable message; poll `action=status` and request the result again.
Incomplete cached payloads are not considered completed results.

New results may include optional market-data quality metadata:
`data_quality` for a single-coin run, or `data_quality_by_coin` for full-range
and portfolio jobs. Each record reports `available_start_ts`,
`available_end_ts`, `incomplete_partitions`, `estimated_missing_candles`, and
`latest_candle_age_seconds`. Missing-candle counts are estimates derived from
the stored one-minute partitions. A full-range backtest includes only data
available in the source store; it does not synthesize history before the
reported start timestamp.

### Get All Trades or Signals

`POST /backtest?action=result_trades`

Reads a paginated trade or signal stream from an already completed job. It does
not start another scan or charge credits.

| Field | Type | Required / default | Description |
|-------|------|-------------------|-------------|
| `job_id` | string | Required | Completed backtest job ID |
| `coin` | string | Optional | Symbol filter for trades and time-sorted signals |
| `offset` | integer | `0` | Zero-based row offset |
| `limit` | integer | `100` | Page size, clamped to 1–200 |
| `stream` | string | `trades` | `trades` returns entered orders; `signals` returns entered and skipped signals |
| `sort_by` | string | Omitted | `time` or `profit_pct`. Sorts the complete selected stream before pagination. |
| `sort_descending` | boolean | `true` | Set `false` for oldest first or lowest return first. Profit sorting keeps skipped signals after entered trades. |
| `tp_mode` | string | Omitted | Optional `body`, `midpoint`, or `wick`; recalculates returned rows from saved raw positions |
| `stop_fill_model` | string | Omitted | Optional `targeted_stop` or `slippage_included`; applies to STOP exits when `tp_mode` is supplied |
| `divide` | integer | Saved portfolio value | Optional portfolio replay override, clamped to 1–20 |
| `position_mode` | string | Saved portfolio value | Optional portfolio sizing override: `compound`, `fixed`, or `risk_pct` |
| `fixed_amount` | number | Saved portfolio value | Optional; required for `position_mode=fixed` |
| `initial_balance` | number | Saved portfolio value | Optional positive starting-balance override |
| `risk_pct` | number | Saved portfolio value | Optional; required for `position_mode=risk_pct` |

Without `sort_by`, records keep their existing source order. Time sorting uses
the signal timestamp on the signal stream and the execution timestamp on the
trade stream, falling back to the other timestamp when needed. Start at
`offset: 0` after changing the sort or direction.

The first trades page (`stream: "trades"`, `offset: 0`) includes
`first_trade_ts` and `last_trade_ts` when the complete selected trade history
is available. They report the earliest and latest entered trade times in Unix
seconds across the selection, including rows beyond the current page. Both are
`null` when the complete selection has no timed entries. Later pages, signal
streams, and known truncated archives omit these fields.

`backtest_history_unavailable` indicates absent archived data.
`backtest_history_temporarily_unavailable` (HTTP `503`) indicates a read
failure and can be retried. `incomplete_portfolio_signal_history` indicates
that a selected portfolio cannot be replayed from its archived inputs.

When `tp_mode` or `stop_fill_model` is supplied, the API replays the job's saved raw positions and returns rows for that exit selection. `stream=trades` returns entered positions; `stream=signals` returns the selected entered and skipped signals. Portfolio requests can include the same sizing controls used by `resimulate_divide`. This does not start another scan or charge credits. A legacy job without saved scenario positions returns HTTP `409` instead of its unselected rows.

For a single-coin slot replay, include `single_coin_slots: true` and the same `divide` used for `resimulate_divide`, together with `tp_mode` and `stop_fill_model`. The page then reflects the selected slot count.

For a selected portfolio replay, include the same `portfolio_selection`, `selected_coins`, `allow_same_coin`, `divide`, sizing and leverage values as the replay request, together with `tp_mode` and `stop_fill_model`. For an independent coin's scenario, use `independent_coin` with the coin symbol.

**Example body:**
```json
{"job_id": "1784936800_6a2326", "offset": 0, "limit": 100, "stream": "trades", "sort_by": "profit_pct", "sort_descending": false}
```

**Example selected exit body:**
```json
{"job_id": "1784936800_6a2326", "offset": 0, "limit": 100, "stream": "trades", "tp_mode": "wick", "stop_fill_model": "targeted_stop"}
```

**Response:**
```json
{"action": "result_trades", "job_id": "1784936800_6a2326", "offset": 0, "limit": 100, "total": 2450, "has_more": true, "trades": []}
```

### Recalculate Saved Backtest Positions

`POST /backtest?action=resimulate_divide`

Replays saved positions with updated portfolio sizing and/or futures leverage.
It does not start a new backtest scan or charge credits. For a single-coin or
full-history result, `leverage` replays the same saved entries, fills and exits
at the selected multiplier. For a portfolio result, leverage is combined with
the chosen allocation settings. Spot remains at 1x. If portfolio-sizing fields
are omitted, the saved job settings are retained. The divide maximum is the
smaller of 20 and the number of unique symbols in the original portfolio;
higher values are clamped.

For an eligible single-coin result, `result` includes `single_coin_max_slots`, based on the maximum historical overlap of closed signals, capped at 20. Send `single_coin_slots: true` and `divide` to replay those saved signals with that many concurrent positions in the same coin. Each entry uses available cash divided by the number of free slots. Values above the reported maximum are rejected. The replay is read-only and uses no credits; incomplete or unavailable raw history returns an error. Open, unclosed signals are not counted in the overlap maximum.

`portfolio_selection: true` with a non-empty `selected_coins` array replays complete saved raw signals for those original job coins. `allow_same_coin` enables concurrent positions in one coin. `max_portfolio_slots` is the peak number of replayable positions open at once for the selected coins and same-coin setting, capped at 20. This count is independent of the starting balance and sizing mode. A higher requested `divide` is reduced to that limit, and the response reports the effective `divide`. In compound sizing, each entry uses free balance divided by free slots. This preview does not change the saved job or its marketplace result and consumes no credits. Missing or incomplete raw signal history returns HTTP `409`.

`peak_portfolio_slots` reports the historical overlap before applying the
20-slot limit. With same-coin overlap enabled, a single coin can reach that
limit. `skip_reason_counts` reports why signals did not enter, including
`no_slot`, `coin_busy`, `low_balance`, `open_unclosed`, and `invalid`.

The shared replay uses every archived signal for the selected coins, including
signals skipped by the independent coin tests. It processes signals in entry
time order, closing positions before evaluating new entries at the same time.
Portfolios with incomplete scenario history return
`incomplete_portfolio_signal_history` and the previous result remains readable.

| Field | Type | Required / default | Description |
|-------|------|-------------------|-------------|
| `job_id` | string | Required | Completed portfolio backtest job ID |
| `divide` | integer | `1` | Concurrent positions. Selected-portfolio replay clamps this to its historical overlap limit, capped at 20. |
| `single_coin_slots` | boolean | `false` | Enable same-coin concurrent position replay; `divide` must not exceed `single_coin_max_slots`. |
| `portfolio_selection` | boolean | `false` | Enable shared-balance replay for selected original coins. |
| `selected_coins` | string array | Required for `portfolio_selection` | Non-empty list of original coins with a strictly positive effective independent return. |
| `eligibility_mode` | string | Optional | `strict` rejects ineligible selections. Developer-key requests, analysis and saves already enforce this. |
| `allow_same_coin` | boolean | `false` | Permit concurrent positions in the same selected coin when slots and funds are available. |
| `independent_coin` | string | Optional | Select an independently simulated coin for its saved scenario replay. |
| `position_mode` | string | `compound` | `compound`, `fixed`, or `risk_pct` |
| `fixed_amount` | number | Required when `fixed` | Positive stake per position. A signal is skipped if available balance cannot cover it. |
| `risk_pct` | number | Required when `risk_pct` (`0.1`–`100`) | Target stop-out loss as a percentage of available free balance. Position size accounts for stop distance, leverage, and modeled commission/spread; the model caps a position loss at its full stake. |
| `initial_balance` | number | Saved job value | Optional positive starting-balance override |
| `leverage` | integer | Saved job value | Optional futures replay leverage, 1–125; spot is forced to 1x |
| `analysis_mode` | string | Optional | `slot_ranking` compares all supported slot counts. `coin_impact` compares the selected portfolio with one coin added or removed. Analysis requests are read-only. |
| `impact_coin` | string | Required for `coin_impact` | Eligible original symbol to add or remove. The comparison needs at least one coin on each side. |

Risk sizing is a backtest estimate: a forced exit, a gap in source data, or an
execution price beyond the modeled stop can produce a different realized loss.

**Example body:**
```json
{"job_id": "1784936800_6a2326", "divide": 3, "position_mode": "compound", "initial_balance": 1000, "leverage": 5}
```

### Compare slot counts and coin impact

Send `analysis_mode: "slot_ranking"` with `portfolio_selection: true`
or `single_coin_slots: true`. Include the replay settings for the selected
portfolio or independent coin. The response includes `best_divide`,
`max_slots`, and a `candidates` entry for each slot count from 1 through
`max_slots`. The server picks the highest net return. Equal returns favor
lower maximum drawdown and then fewer slots.

Send `analysis_mode: "coin_impact"` with `portfolio_selection: true`,
the current `selected_coins`, and `impact_coin`. A selected coin is removed
in the candidate. An unselected coin is added. The response includes
`baseline`, `candidate`, the candidate `selected_coins`, `change`, and
`comparable`. Each summary reports `divide`, `max_slots` for a coin comparison,
`final_balance`, `total_return_pct`, `max_drawdown_pct`, `total_trades`, and
`skipped_count`. Return and drawdown changes are reported in percentage
points as candidate minus baseline. If an overlap limit changes the effective
slot count, `comparable` is false. `recommend_removal` is true only for a
comparable removal with higher return and equal or lower drawdown.

Both modes use the original data period and saved signals with the request's
replay settings. They start no new scan, charge no credits, and cannot be
combined with `save`. An optional `expected_revision` must match the current
`saved_revision`; a stale revision returns HTTP `409`. If the server cannot
complete every candidate within its replay time budget, it returns HTTP `503`
with `portfolio_analysis_unavailable` and no partial ranking.

### Save portfolio and independent results

`POST /backtest?action=resimulate_divide` also accepts `save: true` and
`expected_revision` (the integer `saved_revision` returned by `result` or
`coin_result`, initially `0`). Omitting `save` remains a read-only preview.

Use exactly one scope:

- `portfolio_selection: true`: saves selected coins, divide, same-coin policy,
  initial balance, sizing mode/amount/risk and leverage as the main result.
- `single_coin_slots: true` without `independent_coin`: saves the single-coin
  job's slots and leverage as its main result.
- `single_coin_slots: true` with `independent_coin`: saves only that coin's
  independent slots and leverage, without replacing the shared portfolio.

The server recalculates from complete raw signals; client-supplied metrics
are ignored. No candle scan starts and no credits are charged. A successful
write returns `saved: true`, `saved_settings`, and the new `saved_revision`.
`result` and `coin_result` restore the appropriate saved snapshot. The history
endpoint shows the saved main summary. `result_trades` without explicit replay
settings uses the saved main settings (or the saved coin settings when a coin
is requested); explicit settings still select a preview.

Only original coins with a finite, strictly positive independent net return
can be selected in a new shared replay or save. A verified saved independent
result takes precedence over the original result. Invalid or non-positive
selections return HTTP `400`; incomplete history returns HTTP `409`. Existing
saved results remain readable. A change that would leave a non-profitable
coin in a saved portfolio returns HTTP `409`. Save the portfolio without that
coin before saving its new independent result.

An older first-party account session requesting every completed original
coin for a read-only preview can receive the eligible subset. The response
identifies the effective `selected_coins` and any `excluded_coins`. Use the
effective selection for subsequent requests.

Writes use one atomic conditional snapshot per job. A different stale revision
or a concurrent write returns HTTP `409`; reopen before retrying. Retrying an
identical committed request is idempotent, including after a lost response.
Missing/incomplete raw history or changed source versions fail closed, and a
storage failure never reports a successful save. Only completed jobs can be
saved. Old jobs without complete scenario signals cannot be saved.

**Marketplace:** saved views do not alter the original job, raw signals,
manifest, or original history index. A publisher may select an exact saved
portfolio revision for a listing; its aggregate is used only after its source
ETags are revalidated. Full-range proof and per-coin eligibility still come
from the immutable original backtest. Saved single-coin views do not change
Marketplace results, and later saved-view edits do not rewrite existing listings.

### Walk-Forward Analysis

`POST /backtest?action=walk_forward`

Splits the saved position history into chronological windows and replays those
positions for a robustness comparison. It does not rerun the strategy scan or
charge credits.

| Field | Type | Required / default | Description |
|-------|------|-------------------|-------------|
| `job_id` | string | Required | Completed backtest job ID |
| `wf_windows` | integer | `4` | Number of chronological windows, clamped to 2–20 |

**Example body:**
```json
{"job_id": "1784936800_6a2326", "wf_windows": 4}
```

### Monte Carlo Analysis

`POST /backtest?action=monte_carlo`

Runs a deterministic block-bootstrap robustness analysis over saved positions.
It does not rerun the strategy scan or charge credits.

| Field | Type | Required / default | Description |
|-------|------|-------------------|-------------|
| `job_id` | string | Required | Completed backtest job ID |
| `mc_runs` | integer | `1000` | Simulation count, clamped to 100–5000 |

**Example body:**
```json
{"job_id": "1784936800_6a2326", "mc_runs": 1000}
```

### Delete Backtest

`POST /backtest?action=delete_backtest`

HTTP 409 with `backtest_marketplace_linked` means a listing still references
the job. Unpublishing or archiving the listing preserves the link. HTTP 409
with `backtest_links_unverified` means the server could not establish whether
the job is safe to delete.
HTTP 409 with `backtest_signal_linked` means an owner's personal signal
strategy still has a binding to the backtest's strategy. Remove that signal
binding before deletion; archiving remains available. Signal-link verification
errors fail closed and do not remove the backtest.

| Field | Type | Required |
|-------|------|----------|
| `job_id` | string | Conditional | Preferred for async jobs; deletes the job prefix and removes it from the user index |
| `strategy_name` | string | Conditional | Required with `backtest_key` for the legacy stored-result form |
| `backtest_key` | string | Conditional | Required with `strategy_name` when `job_id` is not supplied |

**Response:**
```json
{"action": "delete_backtest", "success": true, "job_id": "1784936800_6a2326", "deleted_objects": 6}
```

The legacy `{strategy_name, backtest_key}` request remains backward compatible.

### Backtest History

`POST /user?request_type=backtest_history`

The default view lists unarchived jobs, newest first. Keep the filters and
sort settings fixed when requesting another page. Missing metrics sort last.
When the request includes `favorites_only` and omits `archived`, the history
includes both archived and unarchived jobs before applying the favorite filter.
The monthly rate compounds the total return over the test period using
30.4375 days per month and a minimum of one month.

Each job includes `archived`, `favorite`, `delete_protected` and
`avg_monthly_return_pct` (null when unavailable). The owner's
`marketplace_publications` list identifies the linked listings, their
`backtest_saved_revision` and the `saved_settings` captured at publication.
`active_signal_bindings` lists matching personal signal bindings, while
`signal_linked` is true for a protected Marketplace publication or a personal
signal binding. Later edits to the backtest preserve each published snapshot.
Signal-linked records remain protected from deletion; archive them to remove
them from the default history view.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `job_id` | string | No | Select one source job, including archived jobs unless filtered explicitly |
| `archived` | boolean | No | Set to true for archived jobs only |
| `favorites_only` | boolean | No | Set to true to list only jobs marked as favorites |
| `signal_bound_only` | boolean | No | Set to true to return only jobs linked to a personal signal binding or a protected Marketplace publication. Omitting `archived` includes both archived and unarchived linked jobs. |
| `sort_by` | string | No | `created_at` (default), `total_return_pct` or `avg_monthly_return_pct` |
| `sort_order` | string | No | `desc` (default) or `asc` |
| `strategy_name` | string | No | Filter by strategy |
| `coin` | string | No | Filter by coin (e.g. `"BTC"`) |
| `timeframe` | string | No | Filter by timeframe (e.g. `"4h"`) |
| `page_size` | integer | No | Default 25, min 1, max 100 |
| `last_evaluated_key` | string | No | Opaque cursor from the previous filtered page |

**Example body:**
```json
{"strategy_name": "emacross", "coin": "BTC", "timeframe": "4h"}
```

**Response:**
```json
{"ok": true, "data": {"backtests": [{"job_id": "...", "strategy_name": "emacross", "coin": "BTC", "timeframe": "4h", "cost_credits": 1.0, "created_at": 1784936800, "summary": {"total_trades": 7, "win_rate": 71.43, "total_return_pct": 5.46}}], "count": 1, "last_evaluated_key": "base64...", "has_more": true}}
```

Filtering is applied before pagination. The cursor represents the last
`(created_at, job_id)` pair and must be returned unchanged. Legacy job IDs
recover their timestamp when `created_at` is absent. Malformed cursors and
non-integer page sizes return HTTP 400.

---

## Signals

### Active Signals

`POST /user?request_type=active_signals`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string or string[] | No | Filter by strategy. Single string or array. Omit for all signals. |
| `listing_id` | string | No | Filter by exact Marketplace listing ID. Use this when different listings share a title. |
| `page_size` | integer | No | Default 25, min 1, max 50 |
| `last_evaluated_key` | string | No | Opaque cursor returned by the previous page |

**Example body (single strategy):**
```json
{"strategy_name": "emacross"}
```

**Example body (multiple strategies):**
```json
{"strategy_name": ["emacross", "rsibounce"]}
```

**Example body (one Marketplace listing):**
```json
{"listing_id": "lst_abc123"}
```

**Example body (all signals):**
```json
{}
```

**Response:**
```json
{"ok": true, "data": {"signals": [{"position_key": "emacross#BTC#1784850000", "coin": "BTC", "symbol": "BTCUSDT", "market_type": "spot", "timeframe": "4h", "leverage": "1", "order_id": "AUTO#49ef90a3b61d1a22", "strategy_name": "emacross", "owner": "<BEYIN_ID>", "side": "LONG", "signal_mode": "signal_orders", "entry_price": "67234.50", "limit_price": "69500.00", "stop_price": "65800.00", "source": "user", "created_at": 1784850000, "is_active": true, "entry_status": "", "last_entered_at": 0}], "count": 1, "last_evaluated_key": "base64...", "has_more": true}}
```

This read-only account feed requires `read` permission when using a Developer
API key. Signal prices describe the strategy event. Check `entry_status` and
[Get Order History](#get-order-history) for exchange activity.

Filters are evaluated on each result page. Continue while `has_more` is true,
even if a filtered page is empty, and return the opaque cursor unchanged.
Malformed cursors and non-integer page sizes return HTTP 400.

For Marketplace signals, display `public_name` as the listing title. The
`strategy_name` filter accepts this title, which can be shared by multiple
publishers. Filter by the returned `listing_id` to identify a specific listing
across title changes. The response can include `symbol`, `market_type`,
`data_market`, `timeframe`, `leverage`, and `order_id`. `market_type` is the
execution market. If `data_market` is present, it identifies the market that
supplied the candles. A legacy row may omit fields where the original market
details are unavailable. Use `position_key` as the
opaque signal identifier and as `signal_position_key` for a supported order action.

### Preview a Manual Signal Entry

`POST /user?request_type=signal_entry_preview`

Use the signed-in app for this read-only preflight. It checks the owned active
signal, Binance Spot market rules, the current Spot price, and available USDT
balance. Developer API credentials receive `403 first_party_auth_required`.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `signal_position_key` | string | Yes | Active signal owned by the signed-in user |
| `quote_amount_usdt` | number | Yes | USDT amount to spend on the Spot market buy |

Only Spot `BUY`/`LONG` signals are supported. Futures and short signals cannot
be submitted. The preview's estimated quantity uses the current price and may
differ from the exchange fill. The balance check includes a 0.2% fee buffer.

**Example body:**
```json
{"signal_position_key": "emacross#BTC#1784850000", "quote_amount_usdt": 50}
```

**Response:**
```json
{"ok": true, "data": {"signal_position_key": "emacross#BTC#1784850000", "symbol": "BTCUSDT", "market_type": "spot", "side": "BUY", "quote_amount_usdt": "50", "current_price": "67234.50", "estimated_quantity": "0.00074", "minimum_notional": "5", "available_usdt": "125.00", "required_usdt": "50.100", "estimated_fee_buffer_pct": "0.2", "order_type": "MARKET", "irreversible": true}}
```

### Submit a Manually Approved Signal Entry

`POST /user?request_type=signal_entry_submit`

Use the signed-in app for this operation. Developer API credentials receive
`403 first_party_auth_required`.

The client must show the preview and obtain a separate explicit user
confirmation before calling this endpoint. It submits one Spot `BUY MARKET`
order for `quote_amount_usdt`. It does not create TP/SL/OCO exit orders; those
are separate user actions. At most one entry is accepted per active signal
across the app and Telegram.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `signal_position_key` | string | Yes | Active signal owned by the signed-in user |
| `quote_amount_usdt` | number | Yes | Revalidated USDT spend amount |
| `idempotency_key` | string | Yes | 16–128 letters, numbers, `_` or `-`; preserve it across retries |

**Example body:**
```json
{"signal_position_key": "emacross#BTC#1784850000", "quote_amount_usdt": 50, "idempotency_key": "entry_1784850100_5ab2f44c1bb34d2e"}
```

**Response (accepted):**
```json
{"ok": true, "data": {"status": "submitted", "symbol": "BTCUSDT", "market_type": "spot", "side": "BUY", "order_type": "MARKET", "quote_amount_usdt": "50", "executed_quantity": "0.00074", "average_price": "67250.00", "binance_order_id": "123456789", "client_order_id": "BFENT_..."}}
```

If Binance's response is ambiguous, the server checks by deterministic client
order ID. If it still cannot resolve the result, it returns HTTP 202 with
`status: "unknown_checking"`. Check the linked Binance account's order history
before taking another action. Keep the original key and inputs for any retry.
An identical completed request can replay the saved result while the signal is
active. A second entry request for the same active signal with a different key
is rejected with HTTP 409 `signal_already_entered`.

### Signal History

`POST /user?request_type=signal_history`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `filters` | object | No | Filter object (see below) |
| `page_size` | number | No | Default 20, max 50 |
| `last_evaluated_key` | string | No | Pagination cursor (base64) |

**Filter object fields:**

| Field | Type | Description |
|-------|------|-------------|
| `coin` | string | Filter by coin |
| `strategy_name` | string | Filter by strategy |
| `listing_id` | string | Filter by exact Marketplace listing ID |
| `owner` | string | Filter by signal owner |

**Example body:**
```json
{"filters": {"coin": "BTC", "strategy_name": "emacross"}, "page_size": 20}
```

**Response:**
```json
{"ok": true, "data": {"signals": [{"closed_key": "...", "coin": "BTC", "strategy_name": "emacross", "side": "LONG", "signal_mode": "signal_orders", "entry_price": "67234.50", "limit_price": "69500.00", "stop_price": "65800.00", "exit_price": "69500.00", "result": "GAIN", "source": "user", "created_at": 1784850000, "closed_at": 1784950000}], "count": 1, "last_evaluated_key": "base64...", "has_more": true}}
```

Return the opaque cursor unchanged. Malformed cursors and non-integer page
sizes return HTTP 400. Filters are evaluated on each result page; clients
must continue while `has_more` is true even if a filtered page is empty.
A closed signal reports the strategy outcome. Use [Get Order History](#get-order-history)
for tracked exchange orders. For Marketplace signals, display `public_name` as
the listing title. Set `filters.listing_id` to select the exact listing.
Market fields follow the active signal format. Treat `closed_key` as an
opaque signal identifier.

### Signal Detail

`POST /user?request_type=signal_detail`

Read one signal from the authenticated account with a session or a Developer
API key with `read` permission. Send exactly one opaque identifier.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `position_key` | string | One of the two | Identifier from an active signal or a signal-delivery notification. It also resolves the retained signal after closure. |
| `closed_key` | string | One of the two | Identifier from a row in Signal History. |

**Example body:**
```json
{"position_key": "emacross#BTC#1784850000000"}
```

**Response after closure:**
```json
{"ok": true, "data": {"signal": {"position_key": "emacross#BTC#1784850000000", "closed_key": "1784950000#emacross#BTC#1784850000000#AUTO#49ef90a3b61d1a22", "coin": "BTC", "symbol": "BTCUSDT", "market_type": "spot", "data_market": "spot", "timeframe": "4h", "leverage": "1", "order_id": "AUTO#49ef90a3b61d1a22", "strategy_name": "emacross", "owner": "<BEYIN_ID>", "side": "LONG", "signal_mode": "signal_orders", "entry_price": "67234.50", "limit_price": "69500.00", "stop_price": "65800.00", "exit_price": "69500.00", "result": "GAIN", "close_type": "TARGET", "source": "user", "created_at": 1784850000, "closed_at": 1784950000, "status": "closed", "is_active": false, "entry_status": "", "last_entered_at": 0}}, "timestamp": 1784950001}
```

`status` is `opened` or `closed`. Closed signals also include `closed_key`,
`closed_at`, `exit_price`, `result`, and `close_type`. To check actual exchange
fills, use [Get Order History](#get-order-history).

Invalid keys return HTTP 400 `validation_failed`. A missing signal, a signal
outside the caller's account, or a signal removed by retention returns HTTP
404 `signal_not_found`. HTTP 503 `signal_detail_unavailable` can be retried.

---

## Marketplace

### Browse Listings

`GET /tradingdata?request_type=marketplace_browse&limit=50`

Guest-accessible: this endpoint may be called without authentication and is
subject to service-level protections. When credentials are supplied the caller
identity is tracked for audit and entitlement checks.

| Query parameter | Type | Required | Description |
|-------|------|----------|-------------|
| `market_type` | string | No | `"spot"` or `"futures"` |
| `timeframe` | string | No | e.g. `"4h"` |
| `coin` | string | No | Filter by one listed coin |
| `owner` | string | No | Filter by the publisher's six-character Beyin ID |
| `limit` | number | No | Default 50, min 1, max 100 |
| `cursor` | string | No | Opaque cursor returned by the previous page |

**Response:**
```json
{"listings": [{"listing_id": "lst_abc123", "public_name": "Trend Takip Edici", "strategy_name": "Trend Takip Edici", "owner": "AB2JK3", "description": "EMA crossover strategy", "market_type": "spot", "asset_class": "crypto", "provider": "binance", "exchange": "binance", "data_source": "binance", "trading_enabled": true, "timeframe": "4h", "signal_mode": "full", "leverage": 1, "listed_coins": ["BTC", "ETH"], "billing_period": "monthly", "monthly_price_credits": 2, "signal_price_credits": 2, "status": "active", "total_pnl_pct": 12.5, "win_rate_pct": 68.0, "subscriber_count": 5, "total_signals_delivered": 42, "created_at": 1784000000, "is_owner": false, "subscription_status": "", "selected_coins": []}], "count": 1, "next_cursor": "base64...", "has_more": true}
```

`owner` is the publisher's six-character Beyin ID. An invalid legacy ID is
represented by an empty string.

Each listing carries a `backtest_metrics` preview with `start_ts` and `end_ts`
in Unix seconds and `total_trades`. A zero timestamp means the date is
unavailable. When the published snapshot contains a valid equity series,
`equity_curve_pct` contains up to 120 cumulative percentage-return points.

Continue while `has_more` is true and send `next_cursor` unchanged, even after
an empty page. Filter matching and listings closed to new subscribers can leave
a page empty. A null cursor identifies the final page. Malformed cursors return
HTTP 400. A missing or non-integer `limit` uses the default.

### Listing Detail

`GET /tradingdata?request_type=marketplace_listing&listing_id=lst_abc123`

Guest-accessible and subject to service-level protections. The public response
includes the publisher's Beyin ID in `owner`. Use the authenticated `/user`
listing-detail endpoint for caller-specific ownership and subscription state.

For the authenticated caller's ownership and subscription state, use:

`POST /user?request_type=marketplace_listing_detail`

This authenticated form adds `is_owner`, `subscription_status`, and
`selected_coins` for the caller. The `owner` value uses the same publisher ID
as the public response.

Check `can_view_open_signals` before displaying live levels. The server grants
access to the licensed owner and to licensed subscribers during their paid
period. Other viewers receive a placeholder with `redacted=true` and
`entered` for each open or skipped signal. Coin-filtered requests omit
these placeholders. The public route always uses the restricted view.

The public `GET /tradingdata` response is the unwrapped listing object. The
`ok`/`data` envelope shown below is the authenticated `/user` response.

| Field | Type | Required |
|-------|------|----------|
| `listing_id` | string | Yes |

**Response:**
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
      "coins": [{"coin": "BTC", "trade_count": 42, "win_rate_pct": 71.4, "profit_pct": 15.2}],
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

`is_owner` is evaluated for the authenticated caller. When that caller has a
deterministic subscription for the listing, `subscription_status` and
`selected_coins` describe it; otherwise they are an empty string and list.
For full backtest listings, `total_pnl_pct`, `win_rate_pct`, and
`backtest_metrics` preserve the selected verified result's aggregate summary
(saved portfolio replay when a positive `backtest_saved_revision` was selected;
otherwise the immutable original result).
`backtest_metrics.coins` contains eligible per-coin results and is not used to
replace the selected portfolio aggregate. `backtest_metrics.result_view` and
`result_revision` identify the original or saved portfolio snapshot. Later
saved-view edits do not change this snapshot. If the original job can no longer
be verified, `backtest_metrics.result_available` is `false`; the saved
publication snapshot remains available and is labeled as such by clients.
The Marketplace detail displays the selected result's core and advanced
metrics. `backtest_metrics.coins` includes only listed coins that passed
server-side eligibility checks; failed and excluded coins are omitted. Signal
metrics are based on closed strategy signals, not user-entered trades.

Display `public_name` as plain text. `strategy_name` in a Marketplace response
is a compatibility field containing the same public title. Use `listing_id` for
lookups, subscriptions, and listing management. Public and personalized listing
detail omit the private `strategy_key` and `local_strategy_name`. Older listings
use their stored public alias without the generated ID suffix. A listing with
no stored public title receives a generic label.

For verified snapshots, each row of `backtest_metrics.coins` can include
three counts. `portfolio_trade_count` counts entries accepted by the selected
portfolio. `independent_trade_count` counts trades in the standalone coin
result and corresponds to the legacy `trade_count` on that row. `signal_count`
includes skipped signals. Sum the first field across all portfolio assets to
reconcile the portfolio trade count. Missing counts indicate unavailable data.

For full-mode listings, `backtest_metrics.equity_curve_pct` contains up to
120 points normalized to return from the initial balance. The optional
`actual_signal_curve_pct` starts at the backtest's final return when the
first live model position closes. Each entry reserves a share of available
cash based on remaining slots. `divide` comes from the published settings.
The model tracks up to the latest 1,000 listing signals, including skips
and open positions. A `no_slot`, `coin_busy` or `signal_only` event can trigger
a notification without opening a position or changing realized returns.
These figures describe simulated portfolio performance. The existing
publish-time aggregate metrics remain available in that case. For an older
saved-portfolio listing, the server may return a curve only if the exact saved
revision, all original source ETags, listed coin scope, and final return still
match the publication snapshot.

**Errors:** 404 listing not found (or removed and not owner).

#### Backtest trade history

`GET /tradingdata?request_type=marketplace_listing&listing_id=lst_abc123&history=true`

Set `history=true` to read a page of simulated trades from the listing's
published backtest. The response contains `backtest_history` in place of the
listing detail. This view is available while the listing accepts subscribers.

| Query parameter | Type | Description |
|-----------------|------|-------------|
| `history` | boolean | Set to `true` to select trade history. |
| `coin` | string | Optional listed symbol. Omit for the published portfolio. |
| `history_at` | number | Optional chart position between `0` and `1`. Centers the first page near that point. |
| `history_offset` | integer | Optional zero-based offset. Overrides `history_at`. |
| `history_limit` | integer | Optional page size. Default 25, maximum 50. |
| `history_anchors` | boolean | Include verified chart positions in `anchors` when available. Accepts a `coin` filter. |
| `history_all_signals` | boolean | Set to true without `history_at` to include skipped backtest signals, newest first. `entered_total` counts entries. Skipped rows have `entered: false` and `skip_reason`. |
| `history_live` | boolean | Set to true for the listing's live model portfolio, newest signal first, within the latest 1,000 records. |
| `history_sort` | string | Choose `date_desc`, `date_asc`, `return_desc` or `return_asc`. Sorting applies before pagination. Missing sort values come last. Chart positions and anchors retain chronological order. |
| `history_include_live` | boolean | With `history_sort`, merge visible live rows into the historical list before pagination. Live rows carry `live: true`. |
| `history_entered` | boolean | With `history_live=true` or `history_sort`, select only positions the portfolio entered. In sorted responses, `signal_total` and `entered_total` count the selected streams before this filter. |
| `history_status` | string | With `history_live=true`, choose `all` (default), `open` (entered and still open) or `history` (closed and skipped). |

When the archive includes balances, `history_anchors=true` returns a
`chart` with matching return and drawdown arrays. The first anchor is null.
Use the remaining anchors to resolve the positions under the cursor.
`balance_usd` shows the simulated value of an initial USD 100 after each
exit. A coin chart compounds only accepted portfolio entries for that coin
from the same USD 100 baseline. Completed entries include `holding_seconds`
and can include `stop_price`, `target_price` and `close_type`. Older records
may omit the exit reason. Use `exit_price` for the recorded fill. A stop
trigger can differ from that fill because of slippage.

Portfolio rows and chart anchors can include `balance_impact_pct`. This
is the signed percentage change in simulated equity when a position
closes. A 10% return on a position using half of an unchanged portfolio
adds 5% to the portfolio. Other open positions can change the effective
share. Use the returned impact instead of dividing the trade return by
the slot count. Coin-specific projections, skipped signals and open
positions omit this field. The field can also be absent when historical
balances are unavailable.

The default trade view orders rows from earliest to latest exit. Use `offset + rows.length` to
request the next page when `has_more` is true. Trade timestamps use Unix
seconds. `anchor_index` identifies the nearest trade when a chart position
is supplied. An older listing without a verifiable publication archive
returns `available: false`. Invalid paging or a coin outside the listing
returns HTTP 400. The owner and subscribers within their paid period can
request history through the authenticated listing detail with these same fields
in the JSON body. Live portfolio entries describe listing signals. They do
not establish that a subscriber placed an exchange order.

The public listing detail exposes `backtest_metrics.start_ts`, `end_ts` and
`drawdown_curve_pct` when available. Each drawdown point corresponds to the
same index in `equity_curve_pct`. Use `live_end_ts` for the latest signal when
present. `signal_metrics.live_signal_count` includes skipped signals and
`live_entered_count` counts entries in the live portfolio window.
`signal_metrics` also reports realized performance for closed, entered live
positions: `total_return_pct`, `profit_factor`, `sharpe_ratio`,
`sortino_ratio`, `calmar_ratio`, `expectancy_pct`, `exposure_pct`,
`avg_profit_per_trade_pct`, `avg_win_return_pct`, `avg_loss_return_pct`,
`best_trade_pct`, `worst_trade_pct`, `avg_holding_hours`,
`longest_win_streak`, and `longest_loss_streak`. These fields use the same
formulas as saved backtest metrics. Skipped and open signals affect live counts
and signal rate but do not affect realized performance. Treat ratios as
unavailable for display until `closed_count` is positive.

```json
{
  "backtest_history": {
    "available": true,
    "rows": [
      {"coin": "BTC", "time": 1767225600, "exit_time": 1767232800, "entry": 65000, "exit_price": 65650, "profit_pct": 1, "result": "GAIN", "side": "long"}
    ],
    "total": 1,
    "offset": 0,
    "has_more": false,
    "anchor_index": null
  }
}
```

### Subscribe

`POST /user?request_type=marketplace_subscribe`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `listing_id` | string | Yes | |
| `selected_coins` | string[] | No | Legacy field. Valid listing coin codes are accepted. The subscription always covers every listed coin. |
| `resume_renewal` | boolean | No | Set to true when resuming an existing prepaid subscription. This mode cannot create or charge for a new subscription. |

**Validations:** An active license, gift, or demo is required. Demo uses Investor limits. The listing exposes `required_plan`. Self-subscription is rejected and plan coin and strategy limits apply.

**Example body:**
```json
{"listing_id": "lst_abc123"}
```

**Response:**
```json
{"ok": true, "data": {"subscription_id": "sub_5c9f...", "listing_id": "lst_abc123", "public_name": "Trend Takip Edici", "strategy_name": "Trend Takip Edici", "active_coins": ["BTC", "ETH"], "billing_period": "monthly", "monthly_price_credits": 2, "signal_price_credits": 2, "credits_charged": 2, "next_charge_at": 1786600000, "expires_at": 1786600000, "bindings_created": 2}}
```

Subscribing and receiving signals require an active license, including for
a free listing. An active demo or gift also qualifies. Developer API
credentials need the `credits` permission. The subscription ID is deterministic for the authenticated user
and listing. Subscription activation, the first prepaid charge, and one signal
binding per listed coin are committed together. The prepaid period is 30
days. Use `next_charge_at` and `expires_at` as Unix timestamps in seconds.
`signal_price_credits` is the compatibility alias for the monthly price.
Delivery itself does not spend an additional credit.
For a paid subscription, the same commit debits the subscriber and credits the
listing owner; a free subscription moves no credits. After activation, the
subscriber receives a subscription notice and the listing owner receives a new
subscriber notice that identifies the subscriber by their six-character Beyin
ID. Subscription, renewal, low-credit, auto-renewal-stop, and
end-of-subscription notices are localized independently for each recipient
using their saved app language.
Successful paid renewals debit and credit both accounts in one transaction,
then notify both parties. Free renewals also notify both parties without moving
credits.
The initial Marketplace charge and every renewal use only ordinary
`beyin_credits`; support-program `program_credits` are not eligible for this
purchase.

If the subscriber turned off renewal and still has time left in the prepaid
period, send `{"listing_id": "lst_abc123", "resume_renewal": true}`. If the
listing terms still match and the subscriber has valid access, the response
includes `auto_renew: true` and `credits_charged: 0`. Retrying after successful
resumption returns the same renewal state. If the prepaid period has ended,
this mode returns `409 subscription_period_ended` without creating an order or
charging credits. A subscriber whose license expires keeps the prepaid
subscription record through `expires_at`. Renewal requires valid access.

If the response is lost or a retry returns 409, check
[My Subscriptions](#my-subscriptions) for the listing and covered coins.

**Errors:** 400 invalid coins / self-subscribe / listing not active, 402 `insufficient_credits`, 403 `marketplace_license_required`, `plan_coin_limit` or `active_signal_strategy_limit`, 404 listing not found, 409 duplicate subscription, binding conflict, or `subscription_terms_changed`, 410 listing no longer accepts new subscribers, 503 atomic commit unavailable. The `plan_coin_limit` error includes `required_plan` and `required_coins`.

### Unsubscribe

`POST /user?request_type=marketplace_unsubscribe`

| Field | Type | Required |
|-------|------|----------|
| `subscription_id` | string | Yes |

**Response:**
```json
{"ok": true, "data": {"status": "active", "auto_renew": false, "pending_end_reason": "cancelled_by_subscriber", "subscription_id": "sub_xyz789", "expires_at": 1786600000, "bindings_removed": 0}}
```

Unsubscribe turns off renewal but does not end the prepaid period immediately.
The subscription remains active, and its bindings remain usable until
`expires_at`; the scheduled billing process ends it when that period finishes.

### My Listings

`POST /user?request_type=marketplace_my_listings`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `page_size` | integer | No | Default 25, min 1, max 100 |
| `last_evaluated_key` | string | No | Opaque cursor returned by the previous page |

**Response:**
```json
{"ok": true, "data": {"listings": [{"listing_id": "lst_abc123", "public_name": "Trend Takip Edici", "strategy_name": "Trend Takip Edici", "local_strategy_name": "emacross", "status": "active", "accepting_subscribers": true, "signal_mode": "full", "market_type": "spot", "asset_class": "crypto", "provider": "binance", "exchange": "binance", "data_source": "binance", "trading_enabled": true, "timeframe": "4h", "listed_coins": ["BTC"], "coin_scan_status": {"BTC": {"last_scanned_at": 1784950300, "last_delivered_at": 1784950000, "status": "no_signal", "reason": "no_signal"}}, "billing_period": "monthly", "monthly_price_credits": 2, "signal_price_credits": 2, "subscriber_count": 5, "total_signals_delivered": 42, "total_credits_earned": 100.0, "total_pnl_pct": 12.5, "win_rate_pct": 68.0, "created_at": 1784000000}], "last_evaluated_key": "base64...", "has_more": true}}
```

`local_strategy_name` is returned only by this authenticated owner-scoped
endpoint to map a listing back to the publisher's local strategy. Display
the listing's `public_name`.

Each listing includes its published slot count in `divide`. The owner
projection includes `delete_protected` and `delete_protection_reason`.
A protected listing can be published (`published`), awaiting the end of
prepaid access (`prepaid`), or have subscription or signal history
(`subscription_history` or `signal_history`). An empty reason still
requires a final ownership and history check before deletion. Scans
without signals and historical backtest trades do not count as live
signal activity.

`coin_scan_status` is an object keyed by listed coin. A coin can be absent until
its first scan. Both timestamps use Unix seconds and can be `null`.
`last_scanned_at` reflects the latest recorded outcome. Identical outcomes
update that timestamp at most once every five minutes. `last_delivered_at`
records when the notification queue accepted a subscriber alert. Device delivery is tracked separately.

| `status` | Possible `reason` |
|----------|-------------------|
| `delivered` | `null` |
| `no_signal` | `no_signal` |
| `opened` | `portfolio_entered` |
| `skipped` | `live_candle_limit`, `no_active_subscription`, `direction_filtered`, `cooldown`, `duplicate_signal`, `publisher_plan_required`, `coin_busy`, `no_slot`, `signal_only` |
| `error` | `scan_failed`, `strategy_unavailable`, `data_unavailable`, `notification_failed` |
| `null` | `null` when only a delivery timestamp is available |

### My Subscriptions

`POST /user?request_type=marketplace_my_subscriptions`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `page_size` | integer | No | Default 25, min 1, max 100 |
| `last_evaluated_key` | string | No | Opaque cursor returned by the previous page |

**Response:**
```json
{"ok": true, "data": {"subscriptions": [{"subscription_id": "sub_xyz789", "listing_id": "lst_abc123", "public_name": "Trend Takip Edici", "strategy_name": "Trend Takip Edici", "name": "Trend Takip Edici", "creator_beyin_id": "ABC123", "selected_coins": ["BTC"], "status": "active", "end_reason": "", "auto_renew": false, "pending_end_reason": "cancelled_by_subscriber", "billing_period": "monthly", "monthly_price_credits": 2, "signal_price_credits": 2, "signals_received": 12, "credits_spent": 2.0, "next_charge_at": 1786600000, "expires_at": 1786600000, "ended_at": 0, "created_at": 1784000000, "divide": 1, "scope": "", "run_config": {}}], "last_evaluated_key": "base64...", "has_more": true}}
```

For both account lists, return the cursor unchanged to fetch the next result
page. Malformed cursors and non-integer page sizes return HTTP 400.

### List Signal Strategies

`POST /user?request_type=signal_strategy_list` requires `read`. The response includes `active_count`, `published_count`, `license_valid`, `limit` and `strategies`.
Each strategy has an `id`, `source` (`own`, `published` or `marketplace`), `name`,
`coins`, `paused` and `can_pause`. Each published listing uses one active
slot until unpublished, independently of the publisher's personal alerts.
Published entries have `can_pause=false`. Subscription entries include `listing_id`, `owner`, `monthly_price_credits`, `auto_renew`, and `expires_at`. Receiving signals from your own strategy does not spend credits.

### Pause or Resume Signal Strategies

`POST /user?request_type=signal_strategy_set_paused` requires `write`. Send `{"source":"marketplace","id":"sub_5c9f...","paused":true}`. Pausing a personal strategy or subscription releases its active slot and stops new signal delivery for that entry. A pause request for `source=published` returns HTTP 409 with `published_strategy_unpausable`. Paid Marketplace access and renewal follow the subscription's billing state. Resuming may return `403 active_signal_strategy_limit`. Resuming your own multi-timeframe signals without an active Pro or Investor plan returns `403 multi_timeframe_plan_required`. Subscribers with insufficient credits receive a reminder within three days of renewal, and a notice if their subscription ends for insufficient credits.

### Publish Strategy

`POST /user?request_type=marketplace_publish`

Developer API credentials need the `write` permission. Send an
`Idempotency-Key` header of 8–128 letters, digits, `.`, `_`, `:`, or `-` to cover
a lost response. For 24 hours, a matching retry returns the
original listing response with `Idempotent-Replayed: true`. Changed inputs
with the same key return `409 idempotency_conflict`.

For multi-timeframe publication, the owner needs Pro or Investor. Otherwise
the API returns `403 multi_timeframe_plan_required`. Use the current version's
verified backtest with matching windows. A mismatch can return
`409 backtest_timeframe_mismatch`.

The live scanner supports Binance crypto instruments. Publishing returns
`409 live_market_not_supported` for unsupported data markets and
`409 strategy_not_live_compatible` for a strategy that exceeds live scanning
limits. Existing non-Binance listings also reject new subscriptions with
`409 live_market_not_supported`.

For a verified `full` listing, the original completed backtest supplies the
live configuration. The response `run_config` includes `timeframe`,
`data_market` (candle source), `market_type` (execution market),
`position_side`, and `leverage`. A verified two-way Futures strategy uses
`position_side` equal to `both`. Spot listings use `long`.
New full listings use the verified result's `divide` and Futures leverage,
including those of the selected saved revision. Spot leverage is always 1.
An explicit `divide` must match the verified value or publication returns
HTTP 409 with `backtest_settings_mismatch`. Older listings keep their
existing live settings.

The verified backtest must identify the current strategy version. Rerun the
backtest before publishing if the API returns HTTP 409
`backtest_strategy_version_mismatch` or `backtest_runtime_unavailable`.
`backtest_strategy_artifact_unavailable` means the required strategy version
could not be read for verification.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_key` | string | Yes | The publisher's stable `strategy_name`, made up of lowercase letters and numbers |
| `public_name` | string | Yes | Publisher-entered title, 1–64 characters after leading and trailing whitespace is removed. Preserves case, punctuation, and Unicode characters. Line breaks and control characters are invalid. |
| `description` | string | No | Max 500 chars, no HTML |
| `monthly_price_credits` | number | Yes | 0 for a free subscription, or 0.1 - 100 for a paid fixed MONTHLY fee in credits (billing is monthly, prepaid) |
| `signal_mode` | string | No | `"full"` (default) or `"signal_only"` |
| `requested_coins` | string[] | Yes | Non-empty list of selected result coins to evaluate; the server lists only eligible profitable coins |
| `backtest_job_id` | string | Required for `full` | Completed full-range Compound backtest. The server verifies its owner, strategy, sizing, range and raw data. |
| `backtest_saved_revision` | integer | No | `0` or omitted selects the immutable original result. A positive value selects that exact saved portfolio revision returned by the authenticated backtest result view. |

:::{warning}
Requirements for `signal_mode=full`: Select a completed portfolio or single-asset result that proves full available history and has a positive aggregate return. The server resolves the job only under the authenticated user's storage, checks strategy and raw-data integrity, and never trusts a return sent by the client. With `backtest_saved_revision=0` or omitted, the aggregate comes from the immutable original result. With a positive revision, the server requires that exact saved portfolio revision, verifies that its source ETags still match, and requires `requested_coins` to be a non-empty subset of that revision's saved `selected_coins`. The listing's aggregate and immutable publication snapshot come from that server-calculated saved replay; full-range proof and per-coin eligibility remain tied to the immutable original result. If the saved revision or source data changed, the server returns HTTP 409 and the publisher must reopen the backtest and select it again. Only coins with positive original per-coin return, at least 10 trades, and per-trade geometric gain strictly above 1.001 are listed. Ineligible coins are omitted, while the original saved selection and other publication settings remain preserved in the snapshot. The mobile and web publishing forms select a verified result and derive the eligible coin scope automatically. `signal_mode=signal_only` remains available to API clients, requires no backtest and accepts every requested coin.
:::

The selected original result or saved revision must use `position_mode:
compound`. Fixed and risk-based results return HTTP 409 with
`code: "backtest_compound_required"`. Legacy results without a sizing mode
default to Compound. To publish for free, send the number `0` in
`monthly_price_credits`.

`strategy_key` privately maps the listing to the publisher's local strategy.
Marketplace customers receive the supplied `public_name` as the title. Listing
titles can repeat across publishers because `listing_id` uniquely identifies
each listing. The listing's `signal_mode` selects a publication path. For
orders, use the mode reported on the individual active signal and the rules
of the corresponding order endpoint.

**Example body:**
```json
{"strategy_key": "emacross", "public_name": "Trend Takip Edici", "description": "EMA crossover for BTC", "monthly_price_credits": 0, "signal_mode": "full", "backtest_job_id": "job-123", "backtest_saved_revision": 7, "requested_coins": ["BTC", "ETH"]}
```

**Response:**
```json
{"ok": true, "data": {"listing_id": "lst_abc123", "public_name": "Trend Takip Edici", "strategy_name": "Trend Takip Edici", "status": "active", "listed_coins": ["BTC", "ETH"], "rejected_coins": {}, "monthly_price_credits": 0, "billing_period": "monthly", "signal_mode": "full", "backtest_job_id": "job-123", "backtest_saved_revision": 7, "backtest_result_view": "saved_portfolio", "run_config": {"timeframe": "4h", "data_market": "spot", "market_type": "futures", "position_side": "long", "leverage": 3}, "total_pnl_pct": 356.52, "win_rate_pct": 72, "backtest_metrics": {"total_return_pct": 356.52, "win_rate_pct": 72, "total_trades": 80, "max_drawdown_pct": 18.5, "profit_factor": 1.9, "sharpe_ratio": 1.4, "sortino_ratio": 2.1, "calmar_ratio": 1.8, "expectancy_pct": 0.62, "avg_signals_per_month": 18.4}, "backtest_summary": {"BTC": {"pnl_pct": 12.5, "win_rate": 68.0, "trades": 42}, "ETH": {"pnl_pct": 24.0, "win_rate": 70.0, "trades": 38}}}}
```

For a listing that includes only some backtested coins, `backtest_metrics.total_signals`
and `avg_signals_per_month` use the immutable result's per-coin `total_signals`
for `listed_coins`; that sum and its rate are persisted in the publication
snapshot. Legacy listings are recalculated from their immutable result when it
is available. Return and risk metrics remain the selected portfolio aggregate.

**Errors:** 400 invalid strategy, title (`invalid_public_name`), price or coin
list, or no eligible coins (`no_eligible_coins`). 403 if the strategy belongs
to another user. 404 if the strategy is missing. 409 if the backtest is
incomplete, missing, unsupported, too short, unprofitable, or stale.

### Update Listing

`POST /user?request_type=marketplace_update_listing`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `listing_id` | string | Yes | |
| `public_name` | string | No | New listing title, using the same rules as [Publish Strategy](#publish-strategy) |
| `monthly_price_credits` | number | No | 0 for a free subscription, or 0.1 - 100 for a paid monthly fee |
| `description` | string | No | Max 500 chars, no HTML |

The owner can update an active listing's title to restore the original spelling
of an older title. A title-only update preserves the listing ID and subscription
terms.

**Title update request and response:**

```json
{"listing_id": "lst_abc123", "public_name": "Trend Takip Edici"}
```

```json
{"ok": true, "data": {"listing_id": "lst_abc123", "public_name": "Trend Takip Edici", "strategy_name": "Trend Takip Edici", "updated_fields": ["public_name"]}}
```

:::{danger}
Changing the price stops renewal for existing subscribers; their prepaid period
and bindings remain active until expiry.
:::

**Example body:**
```json
{"listing_id": "lst_abc123", "monthly_price_credits": 3, "description": "Updated description"}
```

**Response:**
```json
{"ok": true, "data": {"listing_id": "lst_abc123", "updated_fields": ["monthly_price_credits", "description"], "subscriptions_renewal_stopped": 3, "note": "Price changed 2 -> 3. Existing subscribers keep their prepaid period; auto-renew is turned off."}}
```

Changing the price stops auto-renewal for existing subscribers but does not
remove their bindings or end their already-paid period. New subscribers use the
new price.

**Errors:** 400 nothing to update, invalid title (`invalid_public_name`) or
price, HTML in description, or listing not active. 403 if the caller does not
own the listing. 404 if the listing is missing. 409 if the listing becomes
unavailable during the update.

### Unpublish Listing

`POST /user?request_type=marketplace_unpublish`

| Field | Type | Required |
|-------|------|----------|
| `listing_id` | string | Yes |

Unpublishing removes the listing from browse and blocks new subscriptions and
renewals. If a prepaid subscription is still active, subscribers keep access
until `expires_at`. If there are no active subscriptions, closure is immediate.
The owner can repeat the request to check or finalize closure.

Unpublication preserves the listing, its settings and its links to the strategy
and source backtest. Only a closed listing with no previous subscription or
signal can be permanently removed by the owner. An expired subscription or
a skipped signal still protects the history.

**Response while prepaid access is active:**
```json
{"ok": true, "data": {"status": "active", "accepting_subscribers": false, "riders_notified": 5}}
```

**Response when closure is complete:**
```json
{"ok": true, "data": {"status": "removed", "accepting_subscribers": false, "riders_notified": 0}}
```

### Submit Review

`POST /user?request_type=marketplace_review`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `listing_id` | string | Yes | |
| `rating` | number | Yes | 1-5 |
| `comment` | string | No | Max 500 chars |

:::{note}
An active subscription is required to review. One review per user per listing. Cannot review own listing. If a comment is supplied it must be **at least 10 characters** and may **not contain URLs** (`http://`, `https://`, or `www.`); disallowed markup is rejected.
:::

**Errors:** 400 rating out of range / comment too short / URL in comment / disallowed content, 403 not a subscriber, 404 listing not found, 400 cannot review own listing.

**Example body:**
```json
{"listing_id": "lst_abc123", "rating": 4, "comment": "Great strategy, consistent returns!"}
```

**Response:**
```json
{"ok": true, "data": {"listing_id": "lst_abc123", "rating": 4, "avg_rating": 4.2, "review_count": 8}}
```

### Get Reviews

`GET /tradingdata?request_type=marketplace_reviews&listing_id=lst_abc123&limit=20`

Guest-accessible: callable without authentication, subject to service-level
protections. When credentials are supplied the caller identity is tracked for
rate limiting, audit and entitlement checks.

| Query parameter | Type | Required |
|-------|------|----------|
| `listing_id` | string | Yes |
| `limit` | number | No | Default 20, max 50 |
| `cursor` | string | No | Opaque cursor returned by the previous page |

**Response:**
```json
{"listing_id": "lst_abc123", "reviews": [{"review_id": "7c6c...", "rating": 5, "comment": "Great strategy!", "timestamp": 1784900000}], "count": 1, "next_cursor": "base64...", "has_more": true}
```

`review_id` is a deterministic, privacy-safe hash; the source account identifier used
for duplicate prevention is never returned. Send the cursor unchanged for the
next page. Malformed cursors and non-integer limits return HTTP 400.

---

## Trading Data

Most Trading Data requests accept an authenticated caller, but a subset is
**guest-accessible** (callable without credentials, subject to service-level
protections) — see the guest list in the [Authentication](#authentication)
section. Endpoints not on that list require a tracked caller identity and
return HTTP 401 without one. Some responses may still be license-gated by plan
after the caller is identified (for example, `trend_signals` pages beyond the
first).

### Trend Signals

`GET /tradingdata?request_type=trend_signals&page=0&limit=50`

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `page` | number | No | Page number (default 0). Page > 0 requires license. |
| `limit` | number | No | Items per page (default 50, max 50; values above 50 are clamped) |

**Response:**
```json
{"items": [{"coin_name": "BTC", "graph_type": "4h", "timestamp": "1784900000", "way": "BUY", "is_return_to_trend": false}], "page": 0, "count": 10, "last_page": false}
```

Collection items are lightweight discovery records. Request a selected signal
through `trend_signal_detail` for its metadata and trend-line anchors; fetch
historical candles separately when rendering a full chart.

### Trend Signal Detail

`GET /tradingdata?request_type=trend_signal_detail&coin_name=BTC&graph_type=240&timestamp=1784900000`

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `coin_name` | string | Yes | e.g. `"BTC"` |
| `graph_type` | string | Yes | Signal timeframe exactly as returned by the list. It may be a formatted value such as `"4h"` or a minute value such as `"15"`. |
| `timestamp` | string | Yes | Signal timestamp |

**Response:**
```json
{"item": {"coin_name": "BTC", "graph_type": "4h", "timestamp": "1784900000", "way": "BUY", "is_return_to_trend": false, "trend_data": {"low_trend": [["1784800000000", 12, "67200.5"], ["1784900000000", 90, "68120.0"]]}, "klines_data": []}}
```

`trend_data` contains the calculated high/low trend-line anchor points. Each
point is `[timestamp_ms, candle_index, price]`; the two values are anchors,
not candles. The client draws the line from anchor 1 through anchor 2 and
stops it at the break candle. This response does not provide the full candle
history; use the documented candle-history endpoint when the chart needs it.

### Market Ticker

`GET /tradingdata?request_type=market_ticker&market=spot&page=0&limit=500`

Returns the market list used by the official app. Clients must call this Beyin
Finance API endpoint; they must not call exchange ticker endpoints directly.
The API filters ticker rows through server-maintained exchange metadata so only
symbols currently enabled for trading in the selected market are returned.

Price and quantity precision metadata may exist server-side for symbols that
are not currently trading, but those symbols are excluded from this ticker
catalog until they become trading-enabled again.

Use the precision and symbol metadata returned by the documented market
endpoints. Values can vary by instrument; treat the latest API response as
authoritative and do not depend on a separate file or storage layout.

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `market` | string | No | `spot` or `futures` (default `spot`) |
| `page` | number | No | Page number (default 0) |
| `limit` | number | No | Items per page (default 500, max 1000) |
| `query` | string | No | Alphanumeric symbol search, e.g. `BTC` |
| `favorites` | string | No | Comma-separated USDT symbols prioritized first |

**Response:**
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

If live exchange ticker data is temporarily unavailable, the API may return a
recent verified cache and include `_cache.stale=true`. Clients should show a
stale-data warning when `_cache` is present.

### Market Quote

`GET /tradingdata?request_type=market_quote&symbol=BTCUSDT&market=spot`

Returns a lightweight live quote for chart order preparation. This endpoint
does not submit orders and does not require user Binance credentials. It is
guest-accessible (callable without authentication, subject to service-level
protections); when credentials are supplied the caller is tracked.

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `symbol` | string | Yes | Binance USDT pair, e.g. `BTCUSDT` |
| `market` | string | No | `spot` or `futures` (default `spot`) |

**Response:**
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

For `market=futures`, the response also includes:

```json
{
  "mark_price": "67200.12",
  "funding_rate": "0.0001",
  "next_funding_time": "1784908800000"
}
```

Clients should refresh this endpoint at a low frequency suitable for UI
previews, currently 5 seconds in the mobile chart. Any real order preview or
submission must revalidate bid/ask, funding, commission, precision, notional,
and risk limits server-side.

### Binance Klines

`GET /tradingdata?request_type=get_klines&symbol=BTCUSDT&interval=1h&limit=100&market=spot`

Returns historical Binance candles for Spot or USDⓈ-M Futures market data.
The route is guest-accessible; callers do not send personal Binance
credentials.

| Query parameter | Type | Required | Description |
|-------|------|----------|-------------|
| `symbol` | string | Yes | USDT pair, e.g. `BTCUSDT` |
| `interval` | string | No | Default `1h`. Supported: `1m`, `3m`, `5m`, `15m`, `30m`, `1h`, `2h`, `4h`, `6h`, `8h`, `12h`, `1d`, `3d`, `1w`, `1M` |
| `limit` | integer | No | Default 100, min 1, max 1000 |
| `market` | string | No | `spot` (default) or `futures` |
| `start_time` | integer | No | Inclusive Unix epoch in milliseconds |
| `end_time` | integer | No | Inclusive Unix epoch in milliseconds |

**Response:**
```json
{
  "symbol": "BTCUSDT",
  "interval": "1h",
  "market": "spot",
  "klines": [{
    "open_time": 1784900000000,
    "open": "67000.00",
    "high": "67200.00",
    "low": "66900.00",
    "close": "67100.00",
    "volume": "12.5",
    "close_time": 1784903599999,
    "fetched_at": 1784903600000
  }],
  "count": 1,
  "fetched_at": 1784903600000
}
```

The response is cached briefly. HTTP 400 means Binance rejected the symbol or
interval; HTTP 502 indicates an upstream or fetch failure.

### Market Symbol Info

`GET /tradingdata?request_type=market_symbol_info&symbol=BTCUSDT`

Guest-accessible lookup for current instrument availability and exchange
precision/filter metadata. The result is informational; live order preview
remains authoritative because exchange filters can change.

| Query parameter | Type | Required | Description |
|-------|------|----------|-------------|
| `symbol` | string | Yes | USDT pair such as `BTCUSDT`; `coin` is accepted as an alias |

**Response:**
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

Filter values can be `null` when the current manifest does not contain them.
Do not use missing filter data to submit a live order; `binance_order_preview`
returns an error until the filters are available.

### Market Live (Forex and Commodities)

`GET /tradingdata?request_type=market_live&category=forex&query=EUR`

Returns the cached live quote list for Dukascopy forex or commodity
instruments. This route is guest-accessible and does not use Binance keys.

| Query parameter | Type | Required | Description |
|-------|------|----------|-------------|
| `category` | string | Yes | `forex` or `commodities` |
| `query` | string | No | Case-insensitive substring match against symbol or display name |
| `favorites` | string | No | Comma-separated exact symbols; filters the list before `query` |

**Response:**
```json
{
  "items": [{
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
  }],
  "page": 0,
  "last_page": true,
  "source": "dukascopy",
  "stale": false
}
```

Each quote item also carries `asset_class`, `provider`, `data_source`,
`trading_enabled`, `market_type`, `change_percent_24h`, `quote_volume_24h`,
`price_precision`, `open_time`, and `updated_at`. The current cache writes
`change_percent_24h` and `quote_volume_24h` as `"0"`; they are placeholders,
not calculated performance or volume figures. `stale` is currently returned
as `false` by the route and does not independently verify quote age.

An empty list means no cached result is currently available for that category.

### Market Candles (Forex and Commodities)

`GET /tradingdata?request_type=market_candles&category=commodities&symbol=GOLD&timeframe=1h&limit=200`

Returns candles for supported Dukascopy instruments. A request without
`end_time` first looks for recent Dukascopy candles and falls back to the
stored archive when the live source is unavailable. An `end_time` request reads
directly from the archive.

| Query parameter | Type | Required | Description |
|-------|------|----------|-------------|
| `category` | string | Yes | `forex` or `commodities` |
| `symbol` | string | Yes | Dukascopy symbol such as `EURUSD` or `GOLD` |
| `timeframe` | string | No | Default `1h`; `interval` is an alias. Supported: `1m`, `3m`, `5m`, `15m`, `30m`, `1h`, `2h`, `4h`, `1d` |
| `limit` | integer | No | Default 200; clamped to 200–500 |
| `end_time` | integer | No | Inclusive upper bound on candle open time, in Unix milliseconds. To page backward, send the oldest returned `open_time` minus one. |

**Response:**
```json
{
  "klines": [{"open_time": 1784901600000, "open": "4275.14", "high": "4280.2", "low": "4270.63", "close": "4276.15", "volume": "12.4", "close_time": 1784905199999}],
  "candles": [{"open_time": 1784901600000, "open": "4275.14", "high": "4280.2", "low": "4270.63", "close": "4276.15", "volume": "12.4", "close_time": 1784905199999}],
  "symbol": "GOLD",
  "interval": "1h",
  "timeframe": "1h",
  "source": "dukascopy",
  "count": 1,
  "archived": true,
  "data_through": 1784901600000
}
```

`candles` and `klines` contain the same rows, ordered from oldest to newest.
`archived` indicates the page came from stored data. `data_through` is the
latest returned candle's open time, or `null` for an empty page. Archived
pages may end before the present or contain gaps in coverage. If neither
source is available for a request without `end_time`, the live-price fallback
may return a single synthetic candle whose open and close timestamps are
identical. Archived pages contain only stored historical candles.

### Sentiment Breakout Signals

`GET /tradingdata?request_type=sentiment_breakout_signals&limit=500`

Guest-accessible persisted breakout entries for `BTCUSDT#1h#breakout`. Results
are returned oldest-first so they can be aligned with candle history.

| Query parameter | Type | Required | Description |
|-------|------|----------|-------------|
| `limit` | integer | No | Default 500, min 1, max 500 |
| `before_timestamp` | integer | No | Return signals with a timestamp earlier than this Unix timestamp in seconds |

**Response:**
```json
{
  "market_key": "BTCUSDT#1h#breakout",
  "signals": [{"timestamp": 1784900000, "direction": "LONG", "entry_price": "67000.00", "score": 72}],
  "count": 1,
  "limit": 500,
  "has_more": true,
  "oldest_timestamp": 1784900000,
  "next_before_timestamp": 1784900000
}
```

Send `next_before_timestamp` unchanged as `before_timestamp` for the next
page. When `has_more` is false, `next_before_timestamp` is `null`.

### Market Sentiment

`GET /tradingdata?request_type=trend_indicator&market_key=BTCUSDT%231h`

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `market_key` | string | No | Format: `SYMBOL#timeframe` (default: `BTCUSDT#1h`) |

**Response:**
```json
{"market_key":"BTCUSDT#1h","item":{"market_key":"BTCUSDT#1h","timestamp":1784900000,"score":72,"direction":"BULLISH"},"count":1,"live_candle":{"symbol":"BTCUSDT","market":"spot","interval":"1h","open_time":1784900000000,"open":"118000.00","high":"118250.00","low":"117950.00","close":"118180.00","volume":"12.34","close_time":1784903599999,"is_closed":false,"fetched_at":1784901200000,"age_seconds":0,"cache_status":"fresh"},"live_candle_status":"fresh"}
```

The product fields are `score` (integer sentiment score) and `direction`
(e.g. `"BULLISH"` / `"BEARISH"` / `"NEUTRAL"`). The `item` object may carry
additional fields; **treat any field not documented here as unstable and
ignore it** — do not depend on its presence, name, or value.

For the default `BTCUSDT#1h` key, `live_candle` is a separate, in-progress BTC
spot candle. Its OHLC values describe the current hour so far, and `close` is
the latest sampled price. `open_time`, `close_time`, and `fetched_at` are Unix
timestamps in milliseconds. `is_closed` becomes `true` after that candle has
ended. `age_seconds` reports how old the shared sample is; clients should treat
`cache_status` / `live_candle_status` values `fresh`, `stale`, and
`unavailable` accordingly. The sample is shared and refreshed no more than once
per 60-second window; a client may poll this endpoint to observe updates. When
unavailable, `live_candle` is `null`. The persisted `item` and the history
endpoint remain closed-candle sentiment records and are not rewritten by this
live price data.

### Sentiment History

`GET /tradingdata?request_type=trend_indicator_history&market_key=BTCUSDT%231h&limit=50`

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `market_key` | string | No | Default: `BTCUSDT#1h` |
| `limit` | number | No | Max 200 (default 200) |
| `before_timestamp` | number | No | Pagination: get items before this timestamp |

**Response:**
```json
{"market_key": "BTCUSDT#1h", "items": [{"timestamp": 1784900000, "score": 72, "direction": "BULLISH"}], "count": 50, "limit": 50, "has_more": true, "oldest_timestamp": 1784720000, "next_before_timestamp": 1784720000}
```

---

## General Config & Platform Data

### Get Platform Config

`GET /`

Public — no authentication required. This is the startup configuration the
client fetches before login. Returns platform metadata such as banners and
supported assets. Cache locally and ignore unknown fields.

**Response:**
```json
{
  "GENERAL": "general",
  "banner_urls": ["https://..."],
  "supported_coins": ["BTC", "ETH", "SOL"],
  "active_payments": ["shopier"],
  "payment_gateways": {
    "shopier": {"enabled": true, "base_url": "https://www.shopier.com/beyinfinance"},
    "binance": {"enabled": false}
  },
  "maintenance_mode": false,
  "config": {"maintenance_mode": false},
  "latest_app_version": "0.0.17",
  "min_supported_app_version": "0.0.1",
  "changelog_url": "https://beyinfinance.com/changelog/",
  "payments": {
    "currency": "USDT",
    "investor": {
      "annual": {"amount": 600.0, "credits": 600.0, "product_url": "https://www.shopier.com/beyinfinance/49804460"},
      "monthly": {"amount": 100.0, "credits": 100.0, "product_url": "https://www.shopier.com/beyinfinance/49804460"}
    }
  }
}
```

The example is representative; the response may include additional platform
configuration fields. Shopier product URLs are included per plan and billing
period; for a given plan, both periods usually share one listing URL. In normal
operation Binance Pay is omitted from `active_payments` and its Account ID is
not returned. When emergency checkout is enabled, the response lists Binance
Pay as the active method and includes the Account ID. This visibility setting
does not stop incoming Binance Pay receipt reconciliation.

### Get Available Coins

`POST /user?request_type=available_coins`

No body params. Returns coins that are TRADING on Binance AND have kline data available for backtest/signals.

**Response:**
```json
{"ok": true, "data": {"coins": ["ADA", "AVAX", "BNB", "BTC", "DOGE", "DOT", "ETH", "LINK", "SOL", "XRP"], "count": 285}}
```

Cache this response; the available set changes infrequently.

### Get Platform Notifications

`GET /tradingdata?request_type=platform_notifications&limit=20`

Guest-accessible and subject to service-level protections. Returns system
announcements such as new features and maintenance messages.

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `limit` | number | No | Default 20, max 50 |

**Response:**
```json
{"notifications": [{"title": "New Feature", "body": "Marketplace is now live!", "type": "announcement", "timestamp": 1784900000}], "count": 1}
```

### Get Changelog

`GET /tradingdata?request_type=changelog&limit=50`

Guest-accessible and subject to service-level protections. Returns the platform
release history: the current and minimum-supported app versions
plus dated release entries. Use it to render a "What's New" screen or to decide
whether to prompt for an app update.

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `limit` | number | No | Max entries returned. Default 50, max 200 |
| `since_version` | string | No | Only return entries at or above this app version (for example `0.0.6`) |

**Response:**
```json
{"current_version": "0.0.6", "latest_build": 6, "min_supported_version": "0.0.1", "released": [{"version": "0.0.1", "date": "2026-08-12"}], "entries": [{"title": "Community image and comment fixes", "date": "2026-09-10", "items": ["The image is no longer cropped and opens full screen with pinch zoom."]}]}
```

An entry with a `null` `date` is an uncategorized note attached to the most
recent release. When no changelog has been published yet, `entries` is an empty
list and the version fields are `null`.

---

## AI and Market Data

All AI requests use the short `/ai` resource. Integrator requests use the same
`X-API-Key` + `X-API-Secret` credentials described above. The old `/user` and
`/tradingdata` AI routes are retired and return `410 ai_endpoint_moved`.

### AI Chat

`POST /ai?request_type=ai_chat`

```json
{"message": "BTC için 1 saatlik görünüm nedir?"}
```

The `message` value is required and limited to 4,000 characters. A successful
request deducts `0.03` ordinary `beyin_credits` and returns `cevap` plus optional structured
`veri`. If the AI service is temporarily unavailable, that charge is refunded
and the endpoint returns HTTP 503. Insufficient credits return HTTP 402 with
`{"hata":"Yetersiz kredi","gerekli":0.03}`.

Send a unique `Idempotency-Key` header for each new message. Reuse the same key
only when retrying that exact message after a timeout or uncertain network
result. The server keeps the result for seven days, so a retry returns the
original answer or failure without charging a second time. Reusing a key with a
different message returns HTTP 409 (`idempotency_key_conflict`). A duplicate
that is still running returns HTTP 409 (`ai_chat_in_progress`) with a
`Retry-After` header; retry the same message with the same key after that delay.
When the server confirms a failure and refund, it returns
`ai_chat_failed_refunded`; a later intentional attempt must use a new key.

**Response:**
```json
{"cevap": "...", "veri": {"coin": "BTCUSDT", "market_ratings": []}}
```

### AI Chat History

`POST /ai?request_type=ai_chat_history&limit=50`

The history response is `{"messages":[{"role":"user|assistant","content":"...","timestamp":1784900000}]}`;
`limit` defaults to 50 and is capped at 100.

### Market Analysis

`POST /ai?request_type=market_analysis`

Returns direct market data without generating a chat response. Send `coin` and
optional `vade` in the body.

### Market Commentary

`POST /ai?request_type=market_commentary`

Send `coin` and the previously returned `veri` object to receive a concise
Turkish dashboard commentary. The response is `{"yorum":"..."}`.

### Market Ratings

`POST /ai?request_type=market_ratings`

Send `coin` (optional; defaults to `BTCUSDT`) and receive the multi-timeframe
`market_ratings` list. The response is `{"coin":"BTCUSDT","market_ratings":[]}`.
This is a technical rating feed, not a trade execution endpoint.

---

## Community

### Global Chat - Send Message

`POST /user?request_type=community_chat_message`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `message` | string | Yes | Max 500 characters |
| `channel` | string | No | `global` (default), `lang:tr`, `lang:en`, or an authorized leader channel |
| `reply_to_id` | string | No | Message ID to quote/reply to |

**Response:**
```json
{"ok": true, "data": {"msg_id": "1784990000_<BEYIN_ID>", "sort_key": "1784990000#1784990000_<BEYIN_ID>", "channel": "global"}}
```

### Global Chat - History

`GET /tradingdata?request_type=community_chat&limit=50`

Guest-accessible for reading visible community messages, subject to service-level
protections. Use the returned `next_cursor` as the `cursor`
query parameter for the next page.

| Query parameter | Type | Required | Description |
|-------|------|----------|-------------|
| `limit` | number | No | Default 1000, max 1000 |
| `cursor` | string | No | Cursor returned by the previous page |
| `channel` | string | No | `global` (default), `lang:tr`, or `lang:en`; leader channels are not available on this public route |

**Response:**
```json
{"messages": [{"beyin_id": "<BEYIN_ID>", "message": "BTC looking bullish!", "created_at": "1784990000", "sort_key": "..."}], "count": 50, "has_more": true, "next_cursor": "1784980000#..."}
```

Pass `next_cursor` back as `cursor` to request the next page.
The cursor is `null` and `has_more=false` on the final page.

### Global Chat - Delete Message

`POST /user?request_type=community_chat_delete`

Soft-deletes a chat message. Two callers are authorized:

- a **channel moderator** (admin, or the leader who owns the channel) may delete
  any message in that channel,
- the **author** may delete their own message.

Any other caller receives `403`. The message row is kept and its text is replaced
with a placeholder (`Bu mesaj silindi` for an author deletion,
`Bu mesaj admin tarafından silindi` for a moderator deletion) so thread replies
stay intact.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `sort_key` | string | Yes | `sort_key` of the message to delete |
| `channel` | string | No | Channel identifier, default `global` |

**Response:**
```json
{"ok": true, "data": {"sort_key": "1784990000#1784990000_<BEYIN_ID>", "deleted": true, "deleted_by_author": true}, "timestamp": 1784990100}
```

| Status | Code | Meaning |
|--------|------|---------|
| 400 | — | `sort_key` missing, or `channel` is not a valid channel |
| 401 | `session_expired` | No valid session or API key |
| 403 | `forbidden` | Not a moderator and not the author |
| 404 | `not_found` | Message does not exist in that channel |

### Create Post (Leaders Only)

`POST /user?request_type=community_post_create`

Only users with `community_role: "leader"` can create posts.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `title` | string | No | Post title |
| `content` | string | Yes | Max 5000 characters |
| `image_url` | string | No | HTTPS URL for the attached image |
| `category` | string | No | `analysis` (default), `market`, `strategy`, `signal`, `news`, or `education` |
| `image_keys` | string[] | No | Up to 3 keys returned by `community_upload_url` |

**Response:**
```json
{"ok": true, "data": {"post_id": "post_<BEYIN_ID>_1784990000"}}
```

Followers are automatically notified through their configured channels.

### List Posts

`GET /tradingdata?request_type=community_posts&limit=20`

Guest-accessible for reading visible leader posts, subject to service-level
protections. Pagination uses the opaque `next_cursor` response
value as the next request's `cursor`.
The feed is returned newest-first by `created_at`. Clients must request bounded
pages instead of loading the entire community feed at once.

| Query parameter | Type | Required | Description |
|-------|------|----------|-------------|
| `limit` | integer | No | Default 20, min 1, max 50 |
| `cursor` | string | No | Opaque cursor returned by the previous page |

**Response:**
```json
{"posts": [{"post_id": "...", "author_id": "<BEYIN_ID>", "title": "BTC Analysis", "content": "...", "image_url": "", "like_count": "12", "comment_count": "3", "created_at": "1784990000"}], "count": 20, "has_more": true, "next_cursor": "eyJwb3N0X2lkIjp7IlMiOiIuLi4ifX0="}
```

The cursor is opaque and must be sent back unchanged. Malformed cursors return
HTTP 400 instead of silently restarting at the first page.

### Delete Own Post

`POST /user?request_type=community_post_delete`

Authentication is required. Only the post author can delete the post.
Deletion is immediate for readers: the post is marked hidden and no longer
appears in Akış or Profilim. The record is retained for moderation/audit for 15
days, then permanently removed.

| Field | Type | Required |
|-------|------|----------|
| `post_id` | string | Yes |

**Response:**
```json
{"ok": true, "data": {"post_id": "...", "deleted": true, "delete_after": 1786286000}}
```

**Errors:**
- `400` — `post_id` missing
- `403` — caller is not the post author, or the post is already hidden
- `404` — post not found in the table
- `500` — unexpected database error (logged server-side, not surfaced raw)

### List Author's Posts (Profile)

`POST /user?request_type=community_post_list`

Returns paginated posts for a specific author. Used by the Profilim tab to
display the authenticated user's own posts with per-post delete actions.
Requires authentication.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `author_id` | string | No | Beyin ID of the author; omit to read the global community feed |
| `limit` | integer | No | Default 20, max 50 |
| `last_evaluated_key` | string | No | Opaque cursor returned by previous page |

**Response:**
```json
{"ok": true, "data": {"posts": [{"post_id": "...", "title": "BTC Analysis", "created_at": "1784990000", "like_count": "3", "comment_count": "1"}], "count": 20, "last_evaluated_key": "base64...", "has_more": true}}
```

Posts are sorted newest-first via the `author-index` GSI with
`ScanIndexForward=False`. Send `last_evaluated_key` unchanged as the cursor
for the next page; a malformed cursor returns HTTP 400.

### Like Post

`POST /user?request_type=community_post_like`

| Field | Type | Required |
|-------|------|----------|
| `post_id` | string | Yes |

**Response:**
```json
{"ok": true, "data": {"post_id": "...", "action": "liked"}}
```

**Errors:** 409 if already liked.

### Comment on Post

`POST /user?request_type=community_post_comment`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `post_id` | string | Yes | |
| `comment` | string | Yes | Max 300 characters |

**Response:**
```json
{"ok": true, "data": {"post_id": "...", "comment_id": "comment_<BEYIN_ID>_1784990000", "action": "commented"}}
```

### Report Content

`POST /user?request_type=community_post_report`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `post_id` | string | Conditional | For reporting a post |
| `type` | string | No | `"post"` (default) or `"chat"` |
| `sort_key` | string | Conditional | For reporting a chat message |
| `channel` | string | No | Chat channel when `type="chat"` (default `global`) |
| `reason` | string | No | Short report reason (default `other`, max 120 characters) |

**Response:**
```json
{"ok": true, "data": {"action": "reported"}}
```

### Follow Leader

`POST /user?request_type=community_follow`

| Field | Type | Required |
|-------|------|----------|
| `leader_id` | string | Yes |

**Response:**
```json
{"ok": true, "data": {"leader_id": "<BEYIN_ID>", "action": "followed"}}
```

### Unfollow Leader

`POST /user?request_type=community_unfollow`

| Field | Type | Required |
|-------|------|----------|
| `leader_id` | string | Yes |

**Response:**
```json
{"ok": true, "data": {"leader_id": "<BEYIN_ID>", "action": "unfollowed"}}
```

### List Leaders

`GET /tradingdata?request_type=community_leaders&limit=25`

Guest-accessible and subject to service-level protections.
`is_following` is evaluated for the authenticated caller (and is `false` for
guests); follow and unfollow actions use the `/user` endpoints and require
authentication.

| Query parameter | Type | Required | Description |
|-------|------|----------|-------------|
| `limit` | integer | No | Default 25, min 1, max 50 |
| `cursor` | string | No | Opaque cursor returned by the previous page |

**Response:**
```json
{"leaders": [{"beyin_id": "<BEYIN_ID>", "name": "CryptoTrader", "bio": "Full-time crypto analyst", "is_following": false}], "count": 1, "next_cursor": "base64...", "has_more": true}
```

Return the opaque cursor unchanged; malformed cursors return HTTP 400.

### List Accounts I Follow

`GET /tradingdata?request_type=community_following`

Requires an authenticated account. The result is read from the caller's
following records rather than only from the current leader directory, so
accounts remain visible if their leader role changes.

**Response:**
```json
{
  "following": [{
    "beyin_id": "<BEYIN_ID>",
    "name": "CryptoTrader",
    "nickname": "cryptotrader",
    "bio": "Market educator",
    "avatar_url": "https://example.com/avatar.jpg",
    "community_verified": true,
    "is_verified": true,
    "is_following": true,
    "post_count": 8,
    "comment_count": 23,
    "total_likes": 41,
    "follower_count": 125
  }],
  "count": 1
}
```

### Apply for Community Leader

`POST /user?request_type=community_leader_apply`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `display_name` | string | Yes | Leader Display Name (3-30 Latin alphanumeric chars or spaces, e.g. `"Finans Kulubu"`) |
| `reason` | string | Yes | Reason for application (must be non-empty) |
| `experience` | string | Yes | Trading experience details (must be non-empty) |

The system automatically generates a unique lowercase nickname by removing spaces from `display_name` (e.g. `"Finans Kulubu"` -> `"finanskulubu"`). Returns 409 Conflict if nickname is already taken by another user.

`has_500_followers` must be `true` (you confirm you have at least 500 followers).
Optional social links: `twitter`, `instagram`, `youtube`, `telegram`.

If you already have a **pending** application, calling this again **updates**
it in place (edit your submission) rather than failing. An **approved** leader
cannot re-apply (409).

**Response:**
```json
{
  "ok": true,
  "data": {
    "status": "pending",
    "display_name": "Finans Kulubu",
    "nickname": "finanskulubu",
    "applied_at": 1784990000,
    "updated": false,
    "message": "Application submitted. We will review and notify you."
  }
}
```

### Get Leader Application Status

`POST /user?request_type=community_leader_application_get`

Returns the caller's latest leader application so a client can show its status
and prefill the edit form. No body required.

**Response:**
```json
{
  "ok": true,
  "data": {
    "status": "pending",
    "is_leader": false,
    "display_name": "Finans Kulubu",
    "reason": "...",
    "experience": "...",
    "applied_at": 1784990000,
    "twitter": "",
    "instagram": "",
    "youtube": "",
    "telegram": ""
  }
}
```

`status` is one of `none`, `pending`, `approved`, `rejected`, or `withdrawn`.
An approved leader returns `{"status": "approved", "is_leader": true}`; a user
who never applied returns `{"status": "none", "is_leader": false}`.

### Withdraw Leader Application

`POST /user?request_type=community_leader_application_withdraw`

Cancels a **pending** leader application. The record is marked `withdrawn`
(history is kept) and you may apply again later. No body required.

**Response:**
```json
{"ok": true, "data": {"status": "withdrawn"}}
```

**Errors:** 404 if there is no application, 409 if the latest application is not
pending (already approved/rejected/withdrawn).

### Update Leader Profile

`POST /user?request_type=community_leader_update`

Only accessible by users with approved `"leader"` community role.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `display_name` | string | Yes | New Leader Display Name (3-30 Latin alphanumeric chars or spaces) |
| `bio` | string | No | Updated bio / description |
| `avatar_url` | string | No | Optional new avatar image URL |
| `avatar_key` | string | No | Key returned by `community_upload_url` for a validated uploaded avatar (alias: `avatar_s3_key`) |

**Response:**
```json
{
  "ok": true,
  "data": {
    "display_name": "Finans Kulubu Pro",
    "nickname": "finanskulubupro",
    "community_bio": "Crypto & Forex specialist",
    "avatar_url": "https://...",
    "avatar_s3_key": "<opaque avatar key>"
  }
}
```

---


## Errors

User, Trading Data, and Backtest API errors commonly include a message:
```json
{"error": "Descriptive error message"}
```

Authentication-related errors add an optional machine-readable `code` marker.
The rest of the body shape is unchanged:
```json
{"error": "Invalid JWT token!", "code": "session_expired"}
```

| Code | Meaning |
|------|---------|
| 400 | Bad request / validation error |
| 401 | Credential rejected, revoked, or session token expired |
| 402 | Insufficient credits |
| 403 | Forbidden / license expired |
| 404 | Not found |
| 405 | Operation or method not supported |
| 409 | Conflict (duplicate) |
| 413 | Response exceeds the download limit where documented |
| 422 | Request violates an operation-specific rule |
| 429 | Rate limited |
| 500 | Server error |
| 502 | Upstream exchange did not return a usable response |
| 503 | A required service is temporarily unavailable |

### Error `code` markers

When provided, `code` identifies a failure without requiring clients to parse
the message. The table below covers authentication. Check each operation for
additional codes and the [troubleshooting guide](troubleshooting.md) for retry rules.

| `code` | Meaning | Client action |
|--------|---------|---------------|
| `session_expired` | The session token itself was missing, invalid, or expired. | Clear the stored session and re-authenticate. |
| `invalid_credentials` | The Developer API key or secret was rejected, incomplete, or revoked. | Check both headers and key status. Replace revoked or exposed credentials. |
| `insufficient_api_key_scope` | The credential lacks the permission in `required_scope`. | Check your key's permissions. Issue a replacement with the required permission if authorized. |
| `first_party_auth_required` | The operation is unavailable to Developer API credentials. | Use the official app or dashboard for that operation. |
| `api_key_store_unavailable` | Credentials could not be evaluated because a required service was temporarily unavailable. Always paired with HTTP 503. | Retry with backoff. Do not rotate credentials and do not clear the session. |
| `jwt_required` | A first-party `/backtest` request declared `auth_type=jwt` but did not carry a JWT header. | Wait for session readiness or sign in again; do not fall back to empty legacy credentials. |
| `invalid_token` | The JWT supplied to the backtest surface is malformed, expired, or otherwise invalid. | Refresh the session when possible; otherwise clear it and sign in again. |
| `session_revoked` | The session is no longer accepted. | Clear the local session and sign in again. |

`api_key_store_unavailable` indicates a temporary service failure, not a
rejected credential: it is never a 401 and never a bare 500. It applies to
`api_key_generate`, `api_key_revoke`, `X-API-Key` /
`X-API-Secret` authentication on `/user`, and the same header pair on
`/tradingdata`, `/backtest`, and `/ai`. Invalid or incomplete Developer API
credentials use HTTP 401 with `invalid_credentials`; clients should retry a
503 and must not treat it as a request to replace their credentials.

`session_expired` is returned for a missing, malformed, or expired session
token, for a missing caller identity, and for every operation that rejects an
unauthenticated caller on `/user` and `/tradingdata`. The dedicated
`token_expired` response carries it as well:

```json
{"error": "token_expired", "code": "session_expired", "message": "Your session has expired. Please log in again."}
```

For `/user` and `/tradingdata`, use `401 session_expired` as the signal to renew
or re-establish an app session. Other surfaces have their own session error
codes. A bare HTTP 401 is insufficient to decide whether to discard a session.

### Account linking and login status codes

Manage sign-in and account linking in the Beyin Finance app or dashboard.
For a Developer API integration, use [Authentication](#authentication) and
[Verify authentication](troubleshooting.md#verify-authentication).


### Backtest estimate modes

`POST /backtest?action=estimate` accepts the common strategy, coin(s), and
timeframe fields. Without timestamps it estimates a full-history `full_range`
operation at one credit per billable coin. With timestamps it estimates a
date-range `run`, or a portfolio simulation when the caller sets
`mode=portfolio` for multiple instruments. Custom-date results are not eligible
for Marketplace publishing. Supplying only one timestamp or an inverted range
returns 400. The response includes the fixed/custom `commission_model` and
effective `commission` used in the estimate.

---

## Track Trend Break Signal

Track trend break signals to your personal watchlist. Tracked signals are preserved (do not expire via TTL) as long as at least one user is tracking them.

:::{note}
The previously published `track_signal`, `untrack_signal` and `tracked_signals`
names have been removed and now return 405. Use the canonical names below.
:::

### Track a Trend Break Signal

`GET /tradingdata?request_type=track_trend_break_signal`

Adds the authenticated user to a signal's tracking list and removes the signal's TTL (preventing automatic expiration).

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `coin_name` | string | Yes | Coin symbol (e.g. `"BTC"`) |
| `graph_type` | string | Yes | Timeframe in minutes (e.g. `"240"`) |
| `way` | string | Yes | Signal direction: `"BUY"` or `"SELL"` |
| `timestamp` | string | Yes | Signal epoch timestamp in seconds |

**Response:**
```json
{"tracked": true}
```

**Errors:**
- 400: Missing required fields
- 401: Authentication required (`"code": "session_expired"`)
- 404: Signal not found (expired or never existed)

### Untrack a Trend Break Signal

`GET /tradingdata?request_type=untrack_trend_break_signal`

Removes the authenticated user from a signal's tracking list. If no users remain tracking the signal, the TTL is re-applied and the signal will eventually expire.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `coin_name` | string | Yes | Coin symbol |
| `graph_type` | string | Yes | Timeframe in minutes |
| `way` | string | Yes | Signal direction |
| `timestamp` | string | Yes | Signal epoch timestamp |

**Response:**
```json
{"tracked": false}
```

**Errors:**
- 400: Missing required fields
- 401: Authentication required (`"code": "session_expired"`)

### Get Tracked Trend Break Signals

`GET /tradingdata?request_type=tracked_trend_break_signals`

Returns all trend break signals the authenticated user is currently tracking.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `limit` | integer | No | Max items per page (default 20, max 50) |
| `last_key` | string | No | JSON-encoded pagination cursor from previous response |

**Response:**
```text
{
  "items": [
    {
      "coin_name": "BTC",
      "graph_type": "240",
      "way": "BUY",
      "timestamp": "1720000000",
      "is_return_to_trend": false,
      "klines_data": [...],
      "trend_data": {"high_trend": [...], "low_trend": [...]}
    }
  ],
  "last_key": null
}
```

Tracked items use the documented public signal fields and may include `klines_data` when available. Use `trend_signal_detail` for signal metadata and trend-line anchors, and the candle-history endpoint for chart candles. Clients should rely only on the documented response fields.

**Errors:**
- 401: Authentication required (`"code": "session_expired"`)
