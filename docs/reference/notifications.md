---
description: Personal notifications of your account and announcements of the platform.
---

# Notifications

Read what happened in your account, and what the platform announces.

```{page-operations}
```

## List my notifications

```{operation} POST /user?request_type=notifications_list
:access: key
:permission: read
:summary: Lists your personal notifications, newest first.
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

`type` tells what happened, and `data` holds the IDs you need to open it.

| `type` | `data` can contain |
|--------|--------------------|
| `strategy_created`, `strategy_failed` | `strategy_name`, `generation_id`, `open_editor` |
| `backtest_started`, `backtest_completed`, `backtest_failed` | `job_id`, `strategy_name`, `coin`, `timeframe` |

Other types exist. Show their `title` and `body`.

## Mark notifications as read

```{operation} POST /user?request_type=notifications_mark_read
:access: key
:permission: write
:summary: Marks one notification or all of them as read.
```

Send exactly one of the two fields.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `notification_id` | string | One of the two | The `id` of one notification |
| `all` | boolean | One of the two | `true` for all notifications |

```{request}
{"notification_id": "notification_1784900000"}
```

**Response**

```json
{"ok": true, "data": {"notification_id": "notification_1784900000", "read": true}}
```

**Response for all**

```json
{"ok": true, "data": {"marked_read": 4}}
```

An unknown ID returns `404`.

## List platform announcements

```{operation} GET /tradingdata?request_type=platform_notifications
:access: guest
:permission: read
:summary: Lists messages for everyone, such as market alerts, new features, and maintenance.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `limit` | number | No | Items, up to 50. Default 20. |

```{request}
:query: limit=20
```

**Response**

```json
{
  "notifications": [
    {
      "id": "sentiment_4h_BUY_1784900000",
      "type": "sentiment_alert",
      "title": "▲ Sentiment Alert | 4h",
      "message": "Score: %88.8",
      "timestamp": 1784900000,
      "data": {"tf": "4h", "direction": "BUY", "score": 88.8, "coin": "BTC"}
    }
  ],
  "count": 1
}
```

The text is in `message` here, not in `body`. `data` depends on `type` and can be
missing.
