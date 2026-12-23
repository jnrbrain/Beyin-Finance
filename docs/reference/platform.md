---
description: Public settings, current prices of the plans, and the release history.
---

# Platform

Public information that a program needs when it starts.

```{page-operations}
```

## Get platform settings

```{operation} GET /
:access: guest
:summary: Returns plan prices, app versions, banners, and the maintenance state.
```

```{request}
```

**Response**

```json
{
  "maintenance_mode": false,
  "maintenance_message": "",
  "latest_app_version": "0.0.28",
  "min_supported_app_version": "0.0.28",
  "changelog_url": "https://beyinfinance.com/changelog/",
  "banner_urls": [],
  "active_payments": ["shopier"],
  "payment_gateways": {
    "shopier": {"enabled": true, "base_url": "https://www.shopier.com/beyinfinance"}
  },
  "payments": {
    "currency": "USDT",
    "investor": {
      "max_strategies": 10,
      "max_coins_per_strategy": 20,
      "monthly": {
        "amount": 100.0,
        "credits": 100.0,
        "product_url": "https://www.shopier.com/beyinfinance/49804460"
      },
      "annual": {
        "amount": 600.0,
        "credits": 600.0,
        "product_url": "https://www.shopier.com/beyinfinance/49804460"
      }
    }
  }
}
```

- `maintenance_mode: true` means that the platform is in maintenance.
- `payments` holds the price, the credits, the limits, and the store link of each
  plan.
- `active_payments` names the payment methods that are open now.
- The real answer can contain more fields. Ignore the ones you do not know.

## List app releases

```{operation} GET /tradingdata?request_type=changelog
:access: guest
:permission: read
:summary: Lists what changed in each release of the app.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `limit` | number | No | Entries, up to 200. Default 50. |
| `since_version` | string | No | Only this version and later ones, such as `0.0.6` |

```{request}
:query: limit=50
```

**Response**

```json
{
  "current_version": "0.0.29",
  "latest_released_version": "0.0.29",
  "latest_build": 29,
  "min_supported_version": "0.0.1",
  "released": [{"version": "0.0.29", "date": "2026-12-17"}],
  "entries": [
    {
      "title": "0.0.29",
      "date": "2026-12-17",
      "items": ["Choose a maximum backtest holding time, up to 30 days."]
    }
  ]
}
```

- `min_supported_version` is the oldest app version that still works.
- An entry without a date belongs to the latest release.
