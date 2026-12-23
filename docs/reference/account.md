---
description: Account details, credits, sign-in history, payment history, and favorite coins.
---

# Account

Read who you are, what plan you have, and what happened in your account.

```{page-operations}
```

## Get account info

```{operation} POST /user?request_type=account_info
:access: key
:permission: read
:summary: Returns your plan, credits, connections, settings, and strategies.
```

```{request}
{}
```

**Response**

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
    "connections": {"binance": true, "telegram": false, "google": true},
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

| Name | Meaning |
|------|---------|
| `beyin_id` | Your six-character account code |
| `plan` | `starter`, `plus`, `pro`, or `investor` |
| `beyin_credits`, `program_credits`, `redeem_program_credits` | Your balances. See [Which balance pays](../plans-and-credits.md#which-balance-pays). |
| `license_expires_at`, `demo_expires_at` | When the plan or demo ends, in Unix seconds. `0` means none. |
| `connections` | Whether Binance, Telegram, and Google are linked |
| `referral` | Your invitation code and commissions |
| `strategies` | Your strategies. The key is the permanent `strategy_name`. Show `display_name` to people when it is present. |
| `app_theme` | `light`, `dark`, or `null` when the account follows the device |
| `app_language` | `en`, `tr`, or `null` when it is not known yet |
| `analytics_consent` | Your choice for optional analytics, or `null` when you have not chosen |

## List credit movements

```{operation} POST /user?request_type=credits_history
:access: key
:permission: read
:summary: Lists every credit movement, newest first.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `page_size` | integer | No | Items per page, 1 to 100. Default 50. |
| `last_evaluated_key` | string | No | Cursor from the previous page |

```{request}
{"page_size": 50}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "transactions": [
      {
        "transaction_id": "credit#abc...",
        "type": "adjustment",
        "amount": 0.05,
        "action": "credit_adjustment",
        "description": "Credit adjustment",
        "timestamp": 1784936800
      },
      {
        "transaction_id": "credit#def...",
        "type": "spend",
        "amount": -0.01,
        "action": "economic_news",
        "description": "Economic news fetch",
        "timestamp": 1784936700
      },
      {
        "transaction_id": "credit#telegram-reward",
        "type": "credit",
        "amount": 0.5,
        "action": "telegram_link_reward",
        "description": "Telegram bağlantı ödülü (+0.5 kredi)",
        "timestamp": 1784936900
      },
      {
        "transaction_id": "deposit#payment-1",
        "type": "deposit",
        "amount": 5.0,
        "action": "deposit",
        "description": "Payment abc12345",
        "timestamp": 1784900000
      }
    ],
    "count": 3,
    "last_evaluated_key": "base64...",
    "has_more": true
  }
}
```

- A positive `amount` adds credits. A negative one spends them.
- `action` names the reason: `deposit`, `backtest`, `credit_adjustment`,
  `strategy_generate`, `strategy_refund`, `ai_chat`, `marketplace_signal`,
  `telegram_link_reward`, `google_link_reward`, or `binance_link_reward`.
- `credit_adjustment` is a correction by the system. Show it under that name and
  use the sign of `amount`.
- Linking Telegram for the first time adds 0.5 credits once.
- `transaction_id` never changes. Use it to remove duplicates.

## List sign-ins

```{operation} POST /user?request_type=login_history
:access: key
:permission: read
:summary: Lists sign-in attempts of the last 180 days, newest first.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `page_size` | integer | No | Items per page, 1 to 100. Default 25. |
| `last_evaluated_key` | string | No | Cursor from the previous page |

```{request}
{"page_size": 25}
```

**Response**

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

- `result` tells whether the attempt succeeded, failed, or was blocked by the
  request limit.
- `login_id` never changes. Use it to remove duplicates.
- Attempts with the same `device_group_id` come from the same app installation.
  Do not use the IP address to recognize a device.
- Telegram sign-ins have an empty `ip_address`, because the address belongs to
  Telegram.
- Records with `is_legacy_snapshot: true` come from an older format. They have no
  device group, and their `result` is `unknown`.

## Get plan and demo history

```{operation} POST /user?request_type=license_history
:access: session
:summary: Shows the demo status and the last 50 plan payments.
```

This operation holds private payment data, so it does not accept API keys.

**Response**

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

- `demo.eligible` is `true` only if the account never bought a plan, has no active
  license or gift, and never used the demo.
- Purchases arrive newest first. A refund stays in the list with
  `type: "refund"`.

## Change favorite coins

```{operation} POST /user?request_type=favorite_coin
:access: key
:permission: write
:summary: Adds a coin to your favorites or removes it.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `symbol` | string | Yes | The pair, such as `BTCUSDT` |
| `action` | string | No | `add` (default) or `remove` |

```{request}
{"symbol": "BTCUSDT", "action": "add"}
```

**Response**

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

An account can hold up to 100 favorites.

## Set analytics consent

```{operation} POST /user?request_type=analytics_consent
:access: session
:summary: Saves your choice for optional usage analytics.
```

The choice is optional. If you decline, everything still works.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `granted` | boolean | Yes | `true` to allow optional analytics, `false` to decline or withdraw |

```{request}
{"granted": true}
```

**Response**

```json
{
  "ok": true,
  "data": {"analytics_consent": true, "analytics_consent_updated_at": 1784936800}
}
```

:::{dropdown} What this choice covers
It covers Google Analytics 4 on the website and Firebase Analytics in the app, and
it applies to both. With consent, an app identifier can be linked to your account
to measure purchases. It expires after 180 days, and it is removed after a payment
or when you withdraw.

It does not cover:

- Crash reports from the app, which Firebase keeps for 90 days.
- One service marker per platform and day, kept for 180 days.
- Telegram usage categories, kept for up to 30 days without message text.
:::
