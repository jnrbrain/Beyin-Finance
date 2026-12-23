---
description: Who can use the Education API, its rules, and the public course catalog.
---

# Education API

The Education API runs Beyin Academy: courses, publications, and bundles by leaders
of the community.

## Who can use it

| You are | What you can use |
|---------|------------------|
| A developer with an API key | The public catalog on this page, without a key |
| A student in the app or on the website | This page and [Education: students](education-students.md) |
| A leader who sells courses | All three pages. See [Education: instructors](education-instructors.md). |

API keys do not work here. The operations for students and instructors need the
session of a signed-in person. The app and the website send it for them. They are
listed so that you know what the platform can do.

```{page-operations}
```

## Access

The app and the website send the session in this header:

```text
Authorization: Bearer <session_token>
```

| Operation | Rule | If the rule is not met |
|-----------|------|------------------------|
| Public catalog | No sign-in. With a session, the answer also shows whether you own a product. | |
| Student operations | A valid session | `401` |
| Lessons, progress, and resume | You bought the product. Previews are open. | `403` |
| Orders and refund requests | They belong to you | `404` or `403` |
| Instructor operations | You are a leader | `403` |

## Rules for all operations

### Money

An amount is a whole number in the smallest unit, plus a currency.
`{"amount_minor": 4990, "currency": "USD"}` means $49.90. Never send a decimal
number.

### Long lists

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `cursor` | string | No | The cursor from the previous page |
| `limit` | integer | No | Items per page, up to 50. Default 20. |

Send the cursor back unchanged, with the same filters, sort order, and limit. An
empty cursor means the last page. A cursor expires after a short time. A changed or
expired cursor returns `400`.

### Safe retries

Every operation that changes something needs an `Idempotency-Key` header. Use a new
UUID or ULID for each action, and the same value when you repeat the request. The
same value with other content returns `409 idempotency_conflict`.

### Do not overwrite newer changes

Products, curricula, and bundles come with an `ETag` header, a mark of their current
version. When you update one, send this value in the `If-Match` header. If someone
changed the item in the meantime, the API answers `412`. Read the item again before
you repeat your change.

### Errors

```json
{
  "error": {
    "code": "validation_failed",
    "message": "One or more fields are invalid.",
    "retryable": false,
    "correlation_id": "example-request-id",
    "field_errors": [{"field": "product_id", "code": "required"}]
  }
}
```

Use the status and `error.code` in your program. `retryable` tells whether another
attempt can help. Send `correlation_id` to support when you report a problem.

| Status | Meaning |
|--------|---------|
| `201` | Created. Operations that create something answer with this status. |
| `400` | A field is not valid |
| `401` | The session is missing or not valid |
| `403` | Not allowed: not a leader, not bought, not yours, or the account is suspended |
| `404` | Not found |
| `409` | Conflict with the current state. Read `error.code` before you repeat. |
| `412` | The item changed. Read it again. |
| `422` | The request breaks a rule, for example a refund after the time limit |
| `429` | Too many requests. Wait for `Retry-After`. |
| `503` | Authentication or another service is not available for a moment. Try again and keep the session. |

Every operation can answer `429`. The other pages list only the special cases.

## Public catalog

### List the catalog

```{operation} GET /education/v1/catalog
:access: education-guest
:summary: Lists the published courses, publications, and bundles.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `q` | string | No | Search text, up to 120 characters |
| `topic_ids` | string[] | No | Up to 5 topics. Repeat the parameter for each. |
| `language` | string | No | The language of the product |
| `level` | string | No | `beginner`, `intermediate`, or `expert` |
| `product_type` | string | No | `course`, `publication`, or `bundle` |
| `price_max` | integer | No | The highest price, in the smallest unit |
| `price_currency` | string | No | `TRY`, `USD`, or `EUR` |
| `sort` | string | No | `relevance` (default), `newest`, `rating`, `price_asc`, `price_desc`, or `popularity` |
| `cursor`, `limit` | string, integer | No | See [Long lists](#long-lists) |

```{request}
:query: level=beginner&limit=20
```

### Get a product

```{operation} GET /education/v1/products/{product_id}
:access: education-guest
:summary: Returns one product with its rating and number of students.
```

With a session, `data.owned` tells whether you already have the product.

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `include_web_checkout` | boolean | No | `true` adds `data.web_checkout_available`, which tells whether this person can buy the product on the website |

Show a buy button only if this value and
[the state of the store](#get-the-state-of-the-store) both allow it. If you send an
expired session together with this parameter, the API answers `401`.

### Get the lessons of a product

```{operation} GET /education/v1/products/{product_id}/curriculum
:access: education-guest
:summary: Lists the lessons. Previews can be played, the others are locked until purchase.
```

### Search topics

```{operation} GET /education/v1/topics
:access: education-guest
:summary: Searches the list of topics.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `q` | string | No | Search text, 2 to 120 characters |
| `cursor`, `limit` | string, integer | No | See [Long lists](#long-lists) |

```{request}
:query: q=risk
```

### List the products of a leader

```{operation} GET /education/v1/leaders/{leader_id}/products
:access: education-guest
:summary: Lists the published products of one instructor, in pages.
```

### List the reviews of a product

```{operation} GET /education/v1/products/{product_id}/reviews
:access: education-guest
:summary: Lists the reviews of one product, in pages.
```

### Verify a certificate

```{operation} GET /education/v1/certificates/verify/{verification_token}
:access: education-guest
:summary: Tells whether a certificate is real, and shows the course, the holder, and the date.
```

### Get the state of the store

```{operation} GET /education/v1/commerce/capabilities
:access: education-guest
:summary: Tells whether purchases are possible in a store right now.
```

Send the platform in the `X-Platform` header: `web`, `windows`, `android`, or `ios`.
The answer contains `data.checkout_available`, `data.storefront`, and `data.reason`.

:::{important}
`checkout_available: true` describes the store, not a single product. Purchases,
refunds, and payouts through programs of other companies need a separate release by
Beyin Finance.
:::
