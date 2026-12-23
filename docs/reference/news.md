---
description: Market news with a rating, the daily news index, and the economic calendar.
---

# News and calendar

Read market news that the platform has rated, a daily index of the news mood, and
upcoming economic events. Reading is free.

```{page-operations}
```

## List rated news

```{operation} POST /user?request_type=economic_news
:access: key
:permission: read
:summary: Lists market news with a rating for each article.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `limit` | number | No | Items per page, up to 50. Default 20. |
| `cursor` | string | No | `next_cursor` from the previous page |

```{request}
{"limit": 20}
```

**Response**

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

| Name | Meaning |
|------|---------|
| `sentiment_score` | From negative to positive. `sentiment` is the same in words. |
| `impact` | How strongly the news can move prices: `HIGH`, `MEDIUM`, `LOW`, or `NONE` |
| `confidence` | How sure the rating is, from 0 to 1 |
| `affected_coins`, `affected_markets` | What the news is about |
| `classification_status` | `classified` when the rating is ready, `unclassified` while it is still missing |

An article that is not rated yet has empty or zero values. Show "not rated yet", not
"neutral". Older articles without `classification_status` are rated.

**Errors**

- `400`: the cursor is not valid.
- `503`: try again later.

## List economic events

```{operation} POST /user?request_type=economic_calendar
:access: key
:permission: read
:summary: Lists upcoming or past economic events.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `mode` | string | No | `upcoming` (default) or `history` |
| `horizon_days` | number | No | How many days ahead, up to 30. Default 7. |
| `limit` | number | No | Items per page, up to 50. Default 20. |
| `cursor` | string | No | `next_cursor` from the previous page |

```{request}
{"limit": 20, "mode": "upcoming", "horizon_days": 7}
```

**Response**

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

`impact` comes from the source of the calendar, not from a rating by the platform.
`forecast` is the expected value, and `previous` the last one.

**Errors**

- `400`: the cursor is not valid.
- `503`: try again later.

## Get the daily news index

```{operation} POST /user?request_type=economic_news_sentiment_history
:access: session
:effect: Reads data
:summary: Returns one number for the news mood of each day, from -5 to +5.
```

The app and the website use this operation. With a key, use the
[public news preview](#get-the-public-news-preview), which contains the same
index.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `days` | number | No | Finished days, 1 to 365. Default 90. |

```{request}
{"days": 90}
```

**Response**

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

- `-5` is very negative, `+5` is very positive, and `0` is balanced.
- `index: null` means that the day had no rated news. Show a gap, not a zero.
- Days follow Istanbul time. Today is missing, because it is not over.
- The counts group the articles by mood (`positive`, `neutral`, `negative`) and by
  impact. `important` means high or medium impact.

:::{dropdown} How the index is calculated
Each article counts by its confidence and its impact: high 1.5, medium 1.0, low 0.5.

1. The balance is the weight of positive news minus the weight of negative news,
   divided by the weight of all news. Neutral news counts in the total, so it pulls
   the index towards zero.
2. The mean score is the weighted average of the article scores, divided by 5.
3. The day gets 60% of the balance plus 40% of the mean score.
4. This value is multiplied by `5 × (1 − e^(−weight / 20))`. A day with few articles
   stays closer to zero.

Articles without a rating, without an impact, or outside the topic do not count.
:::

**Errors**

- `400`: `days` is outside 1 to 365.
- `503`: try again later.

## Get the public news preview

```{operation} GET /tradingdata?request_type=economic_public_preview
:access: guest-only
:summary: Returns the daily news index, the latest article, and the next event. No account needed.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `days` | number | No | Finished days of the index, 1 to 365. Default 90. |

```{request}
:query: days=90
```

**Response**

```json
{
  "ok": true,
  "data": {
    "timezone": "Europe/Istanbul",
    "scale": {"min": -5, "max": 5},
    "days": 90,
    "news": [
      {
        "id": "news_123",
        "title": "Latest market news",
        "source": "example",
        "timestamp": 1797420000
      }
    ],
    "calendar": [
      {
        "id": "cal_123",
        "title": "Next economic event",
        "event_time": "2026-12-18T13:30:00Z",
        "timestamp": 1797600600
      }
    ],
    "points": [
      {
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
      }
    ],
    "generated_at": "2026-12-17T10:00:00+00:00"
  },
  "timestamp": 1797501600
}
```

- `news` and `calendar` contain at most one entry each.
- The answer can be up to three minutes old.
- Leave out the key headers. With a key, this operation returns
  `403 first_party_auth_required`.

**Errors**

- `400`: `days` is outside 1 to 365.
- `503`: try again later.
