# Beyin Finance Education API Reference

The Education Marketplace lets **instructors** publish and sell courses,
publications, and bundles, and lets **students** buy, learn, track progress,
and earn verifiable certificates.

**Base URL:** `https://api.beyinfinance.com`

All education routes are versioned under `/education/v1` and are relative to the
base URL, for example:

```
GET https://api.beyinfinance.com/education/v1/catalog
```

This reference covers the surface relevant to **students**, **instructors**
(the Leader Studio), and **developers** integrating with them. Internal
moderation, review-queue, and back-office operations are out of scope and are
not part of the public API.

```{admonition} Checkout availability

Read [Commerce Capabilities](#get-commerce-capabilities) for the current
storefront before showing a purchase action. A true `checkout_available` only
describes the storefront capability. An individual product must also be
purchasable. End-to-end purchase, refund, and payout availability for third-party
integrations requires a separate launch confirmation.
```

---

## Authentication

Education operations that require authentication use a first-party Beyin Finance
session, presented as a Bearer token. Developer API keys cannot authenticate
these operations.

```
Authorization: Bearer <session_token>
Content-Type: application/json
```

Some web and mobile clients also send `device_platform` for cross-service
compatibility. Education accepts it in CORS, but it does not authenticate a
caller or change Education behavior. Browser preflight also allows `X-Platform`,
the separate storefront selector used by
[Commerce Capabilities](#get-commerce-capabilities) and checkout.

Public catalog reads accept an optional token: they work unauthenticated, and
when a token is present the response is enriched with viewer-specific state
(such as whether you already own a product). Public certificate verification
requires no token at all.

Every non-public operation is authorized by the caller's **session identity**
and, depending on the operation, one of three additional checks. There is no
separate scope-granting step — authorization follows directly from who you are
and what you own:

| Authorization | Applies to | Failure |
|---------------|-----------|---------|
| **Authenticated session** | Student operations: checkout, orders, learning dashboard/library/progress, reviews, questions, certificates | `401` if the session is missing or invalid |
| **Entitlement / ownership** | Playback beyond previews, progress, and resume require entitlement to the product. Orders and refund requests are restricted to their owner. | `403` for missing entitlement. Order lookup returns `404` when no order is visible to the caller. |
| **Leader role** | Every `/education/v1/studio/*` endpoint requires the caller to hold a community-leader (instructor) role | `401` if unauthenticated, `403` if authenticated without the leader role |

On operations that require authentication, a missing or invalid token returns
HTTP 401. See [Errors](#errors).

---

## Conventions

These conventions apply to every education endpoint.

### Money

All monetary values are an integer **`amount_minor`** plus an ISO 4217
**`currency`**. For example `{"amount_minor": 4990, "currency": "USD"}` is
`$49.90`. Never send or parse a decimal amount — always use minor units.

### Pagination

List endpoints are cursor-paginated:

| Query parameter | Type | Description |
|-----------------|------|-------------|
| `cursor` | string | Opaque cursor returned by the previous page. Omit for the first page. |
| `limit` | integer | Page size. |

Send the returned cursor back unchanged with the same catalog filter, sort, and
limit values to fetch the next page. A null cursor means the final page.
Cursors are signed, short-lived, and bound to the original query; a malformed,
expired, or query-mismatched cursor returns HTTP 400 instead of silently
restarting at page one. `limit` defaults to 20 and is capped at 50.

### Idempotency

Send an **`Idempotency-Key`** header on operations that specify it:

```
Idempotency-Key: 3f9a1c7e-2b8d-4a6f-9c1e-77b0a2d4e5f6
```

Use a UUID or ULID. Generate it once per logical operation and preserve it and
the request body for retries that the operation supports. Certificate
issuance and refund creation can replay a stored result for the same key
and body. A `409 idempotency_conflict` indicates the key was already used
with a different body.

### Optimistic concurrency (ETag / If-Match)

Editable resources (studio products, draft curricula, bundles, enrollment
revision adoption) return an `ETag`. To update one, send the last ETag you
received in an **`If-Match`** header. If the resource changed in the meantime
the API returns HTTP 412 (Precondition Failed) so you never overwrite a newer
version blindly.

---

## Student Flow

A typical student journey and the endpoints for each step:

1. **Discover** — Browse the [catalog](#list-catalog), open a
   [product](#get-product-detail), preview its
   [curriculum](#get-curriculum-preview) and read
   [reviews](#list-product-reviews).
2. **Buy** — Check [commerce availability](#get-commerce-capabilities). If the
   product is purchasable, create a [checkout session](#create-checkout-session)
   and check the [order](#get-order-status) for payment and entitlement.
3. **Learn** — Find purchases in your [library](#list-my-library), open the
   [dashboard](#get-my-dashboard), [resume](#get-resume-target) where you left
   off, and stream lessons through a
   [playback session](#create-playback-session).
4. **Track** — Progress is server-authoritative via
   [playback events](#append-playback-events) and
   [reading progress](#update-reading-progress).
5. **Engage** — [Ask questions](#create-a-question) and leave a
   [review](#create-or-update-my-review).
6. **Finish** — Request a [certificate](#request-certificate-issuance); anyone
   can [verify](#verify-a-certificate) it publicly.
7. **Change of mind** — Request a [refund](#create-a-refund-request) within the
   15-day policy window.

---

## Public Endpoints

No token required (an optional token enriches the response). Rate limited.

### List Catalog

`GET /education/v1/catalog`

Paginated catalog with filters.

| Query parameter | Type | Description |
|-----------------|------|-------------|
| `q` | string | Free-text search (max 120 chars) |
| `topic_ids` | string[] | Up to 5 topic IDs (repeat the parameter) |
| `language` | string | Filter by language |
| `level` | string | `beginner`, `intermediate`, or `expert` |
| `product_type` | string | `course`, `publication`, or `bundle` |
| `price_max` | integer | Maximum price in minor units |
| `price_currency` | string | `TRY`, `USD`, or `EUR` |
| `sort` | string | `relevance` (default), `newest`, `rating`, `price_asc`, `price_desc`, `popularity` |
| `cursor`, `limit` | | See [Pagination](#pagination) |

**Errors:** 400 invalid filter, 429 rate limited.

### Get Product Detail

`GET /education/v1/products/{product_id}`

Full product detail including rating, student count, and — when a token is
supplied — viewer state such as ownership.

**Errors:** 404 not found, 429 rate limited.

Set `include_web_checkout=true` to receive `data.web_checkout_available` for
the current viewer. It is true when the published paid product has an active
Shopier listing and the seller and provider pass checkout checks. It is false
for viewers who already have access. Use `data.owned` to show the course
instead of a purchase action. Use both the product flag and
[Commerce Capabilities](#get-commerce-capabilities) to show a paid web
purchase action. Free acquisition is separate from paid checkout. When a session
is supplied with this option, an invalid or expired session returns HTTP 401.

### Get Curriculum Preview

`GET /education/v1/products/{product_id}/curriculum`

Locked/preview lesson tree for a published product. Preview lessons are
playable; the rest are marked locked until purchase.

**Errors:** 404 not found, 429 rate limited.

### Search Topics

`GET /education/v1/topics`

Topic taxonomy search.

| Query parameter | Type | Description |
|-----------------|------|-------------|
| `q` | string | Search query, min 2 and max 120 chars |
| `cursor`, `limit` | | See [Pagination](#pagination) |

**Errors:** 400 query too short, 429 rate limited.

### List a Leader's Products

`GET /education/v1/leaders/{leader_id}/products`

Published products for a specific instructor (community leader). Cursor
paginated.

**Errors:** 404 leader not found, 429 rate limited.

### List Product Reviews

`GET /education/v1/products/{product_id}/reviews`

Paginated reviews for a product.

**Errors:** 404 not found, 429 rate limited.

### Verify a Certificate

`GET /education/v1/certificates/verify/{verification_token}`

Public certificate verification — **no authentication required**. Returns
whether the token is valid and the certificate's public details (course,
holder, issue date).

**Errors:** 404 unknown token, 429 rate limited.

### Get Commerce Capabilities

`GET /education/v1/commerce/capabilities`

Returns `data.checkout_available`, `data.storefront`, and `data.reason`, along
with details about supported checkout modes. Send the actual client storefront
in `X-Platform` (`web`, `windows`, `android`, or `ios`). Use the current response
and the product's eligibility to decide whether to show a purchase action.

**Errors:** 429 rate limited.

---

## Student Endpoints

Student endpoints require an authenticated session except for guest playback
of preview lessons. Where noted, accessing a resource also requires entitlement
or ownership.

### Create Checkout Session

`POST /education/v1/checkouts`

Initiates a purchase. Requires an `Idempotency-Key` header. Check `data.action`
before sending a customer to payment. `mode: "unavailable"` means checkout
cannot continue. Use the server's [order status](#get-order-status) to verify
payment and entitlement after checkout.

For new checkouts, retry a lost response with the original `Idempotency-Key`,
product, price version, and storefront. The retry returns the same order and
sets `Idempotent-Replayed: true`. Changing those inputs with the same key
returns `409 idempotency_conflict`. A processed or expired order returns
`action.mode: "unavailable"`. If you have the order ID, you can also check
its status directly.

**Errors:** 400 validation, 401 unauthorized, 409 conflict (duplicate),
422 unprocessable (e.g. checkout closed / not purchasable), 429 rate limited.

### Get Order Status

`GET /education/v1/orders/{order_id}`

Owner-scoped order detail (only the order's creator can read it). Poll this after checkout to observe payment
progress and entitlement grant.

**Errors:** 401, 404 order unavailable to the caller, 429.

### Get My Dashboard

`GET /education/v1/me/dashboard`

Learning summary with in-progress and completed counts. Served
`Cache-Control: private, no-store`.

**Errors:** 401, 429.

### List My Library

`GET /education/v1/me/library`

Deduplicated entitlement products with per-product status. Cursor paginated,
`private, no-store`.

**Errors:** 401, 429.

### Get Resume Target

`GET /education/v1/me/enrollments/{product_id}/resume`

Requires entitlement to the product. Last server-authoritative
lesson/checkpoint so the client can resume exactly where the student stopped.

**Errors:** 401, 403 no entitlement, 404 not found, 429.

### Get Enrollment Progress

`GET /education/v1/me/enrollments/{product_id}/progress`

Requires entitlement to the product. Detailed progress for one enrolled product.

**Errors:** 401, 403, 404, 429.

### Adopt Curriculum Revision

`POST /education/v1/me/enrollments/{product_id}/revision-adoptions`

Opt in to complete a newer curriculum revision. Requires `Idempotency-Key` and
`If-Match` (see [Optimistic concurrency](#optimistic-concurrency-etag--if-match)).
Returns updated enrollment progress.

**Errors:** 401, 403, 409 conflict, 412 precondition failed, 429.

### Create Playback Session

`POST /education/v1/products/{product_id}/playback-sessions`

Starts a secure video playback session. Guests can request lessons marked as
previews. Other lessons require a first-party session and entitlement to the
product. The response includes short-lived playback credentials.

**Errors:** 401, 403 no entitlement, 409, 429. Returns `201 Created`.

### Append Playback Events

`POST /education/v1/playback-sessions/{session_id}/events`

Sequential heartbeat / seek / pause / rate event batches. Progress is derived
server-side from these events (with anti-cheat validation), not from
client-reported percentages. Requires `Idempotency-Key`.

**Errors:** 400, 401, 403, 409 out-of-order/duplicate, 429.

### Close Playback Session

`DELETE /education/v1/playback-sessions/{session_id}`

Idempotent session close that persists the last checkpoint. Requires
`Idempotency-Key`.

**Errors:** 401, 403, 429.

### Update Reading Progress

`PUT /education/v1/me/enrollments/{product_id}/reading-progress`

Versioned checkpoint for PDF/article reading progress. Requires
`Idempotency-Key`. Returns updated enrollment progress.

**Errors:** 401, 403, 429.

### Create or Update My Review

`PUT /education/v1/products/{product_id}/reviews/me`

Upsert your own review (rating + comment) for a product. Requires
`Idempotency-Key`.

**Errors:** 400, 401, 403 (e.g. no entitlement), 429.

### Delete My Review

`DELETE /education/v1/products/{product_id}/reviews/me`

Delete your own review. Requires `Idempotency-Key`. Returns a deletion receipt.

**Errors:** 401, 403, 404, 429.

### Create a Question

`POST /education/v1/products/{product_id}/questions`

Ask a question on a product you are entitled to. Requires `Idempotency-Key`.
Returns `201 Created`.

**Errors:** 400, 401, 403 no entitlement, 429.

### Resolve a Question

`PATCH /education/v1/questions/{question_id}`

Mark your question resolved or update its state. Requires `Idempotency-Key`.

**Errors:** 401, 403, 404, 409, 429.

### Create a Refund Request

`POST /education/v1/orders/{order_id}/refund-requests`

Initiate a refund within the **15-day** policy window. Requires
`Idempotency-Key`. Returns `201 Created`.

**Errors:** 400, 401, 403, 409 (already requested), 422 (outside window /
not refundable), 429.

### Get a Refund Request

`GET /education/v1/orders/{order_id}/refund-requests/{refund_request_id}`

Owner-scoped refund request status.

**Errors:** 401, 403, 404, 429.

### Request Certificate Issuance

`POST /education/v1/me/certificates`

Request certificate generation after completing a course. Requires
`Idempotency-Key`. Returns `201 Created` with the certificate (including its
public verification token).

**Errors:** 400, 401, 403 (not completed), 409 (already issued), 429.

### List My Certificates

`GET /education/v1/me/certificates`

Paginated list of your certificates.

**Errors:** 401, 429.

---

## Instructor Endpoints (Leader Studio)

For approved community **leaders** publishing and managing paid content.
Every endpoint in this section requires the caller to hold the **leader**
role (`community_leader`, `admin`, `moderator`, `leader`, or `owner`); a plain
authenticated session is rejected with `403`. All state changes require an
`Idempotency-Key`; metadata edits also require `If-Match`.

### Instructor Flow

1. **Onboard** — Check [seller status](#get-seller-status) gates, then
   [start onboarding](#start-seller-onboarding) (contract, tax, e-document,
   bank, identity).
2. **Author** — [Create a product](#create-a-product) draft and
   [edit its metadata](#update-a-product); [replace the draft
   curriculum](#replace-draft-curriculum).
3. **Upload media** — [Create an upload](#create-an-upload), fetch
   [part URLs](#get-presigned-part-urls), upload each part to its presigned
   URL, report [part receipts](#report-part-completions), then
   [complete](#complete-an-upload) it. [Reconcile](#reconcile-upload-parts),
   [retry](#retry-upload-processing), or [abort](#abort-an-upload) as needed.
4. **Publish** — [Submit for review](#submit-a-product-for-review); later
   [unpublish](#unpublish-a-product) to stop new sales.
5. **Bundle** — [Create](#create-a-bundle) and [update](#update-a-bundle)
   bundles of your own products.
6. **Support & earn** — [Answer questions](#answer-a-question), read
   [sales analytics](#get-sales-analytics), and review
   [payout statements](#list-payout-statements).

### Get Seller Status

`GET /education/v1/seller/status`

Vendor readiness gates: contract, tax, e-document, AP bank, and identity.

**Errors:** 401, 403, 429.

### Start Seller Onboarding

`POST /education/v1/seller/onboarding-sessions`

Initiate an onboarding session for a community leader. Requires
`Idempotency-Key`. Returns `201 Created`.

**Errors:** 401, 403, 409, 429.

### Create a Product

`POST /education/v1/studio/products`

Create a new course or publication draft. Requires `Idempotency-Key`. Returns
`201 Created`.

**Errors:** 400, 401, 403, 409, 429.

### Update a Product

`PATCH /education/v1/studio/products/{product_id}`

Metadata update. Requires `Idempotency-Key` and `If-Match`.

**Errors:** 400, 401, 403, 409, 412, 429.

### Delete a Product Draft

`DELETE /education/v1/studio/products/{product_id}`

Permanently deletes a product owned by the signed-in leader. The product must
have no paid orders; otherwise the API returns `409 has_paid_orders` and the
admin refund/takedown flow is required. The request requires
`Idempotency-Key` and a leader session. It does not accept Developer API keys.

| Path parameter | Type | Required | Description |
|----------------|------|----------|-------------|
| `product_id` | string | Yes | ID of the owned draft or product without paid orders |

**Errors:** 401, 403, 404, 409, 429.

### Replace Draft Curriculum

`PUT /education/v1/studio/products/{product_id}/curriculum`

Full replacement of the draft curriculum tree. Requires `Idempotency-Key` and
`If-Match`.

**Errors:** 400, 401, 403, 409, 412, 429.

### Create an Upload

`POST /education/v1/studio/uploads`
Register a multipart upload; returns the part policy and lease. Requires
`Idempotency-Key`. Returns `201 Created`.

**Errors:** 400, 401, 403, 409, 429.

### List Uploads

`GET /education/v1/studio/uploads`
Your transfers, cursor paginated.

| Query parameter | Type | Description |
|-----------------|------|-------------|
| `status` | string | `pending`, `uploading`, `processing`, `completed`, `failed`, `aborted` |
| `cursor`, `limit` | | See [Pagination](#pagination) |

**Errors:** 401, 403, 429.

### Get Presigned Part URLs

`POST /education/v1/studio/uploads/{upload_id}/part-urls`
Batch presigned URLs for **missing parts only** (max 16 per call). Requires
`Idempotency-Key`. Each URL expires as indicated by the response. Keep these
URLs out of logs and shared caches and use them only for the intended upload.

**Errors:** 400, 401, 403, 404, 409, 429.

### Report Part Completions

`POST /education/v1/studio/uploads/{upload_id}/part-receipts`
Idempotent part-completion reporting. Requires `Idempotency-Key`. Returns the
updated upload status.

**Errors:** 400, 401, 403, 404, 409, 429.

### Get Upload Status

`GET /education/v1/studio/uploads/{upload_id}`
Server snapshot of upload status (authoritative, not client-reported bytes).

**Errors:** 401, 403, 404, 429.

### Abort an Upload

`DELETE /education/v1/studio/uploads/{upload_id}`
Idempotent cancellation. Requires `Idempotency-Key`.

**Errors:** 401, 403, 404, 429.

### Reconcile Upload Parts

`POST /education/v1/studio/uploads/{upload_id}/reconcile`
Reconcile uploaded parts after a client or process interruption. Requires
`Idempotency-Key`.

**Errors:** 401, 403, 404, 409, 429.

### Complete an Upload

`POST /education/v1/studio/uploads/{upload_id}/complete`
Validate checksum/manifest and trigger processing. Requires `Idempotency-Key`.

**Errors:** 400, 401, 403, 404, 409, 422, 429.

### Retry Upload Processing

`POST /education/v1/studio/uploads/{upload_id}/processing-retries`
Retry processing for retryable errors only. Requires `Idempotency-Key`.

**Errors:** 401, 403, 404, 409, 422, 429.

### Submit a Product for Review

`POST /education/v1/studio/products/{product_id}/submissions`

Create an immutable review snapshot for moderation. Requires `Idempotency-Key`.
Returns `201 Created` with a submission receipt.

**Errors:** 400, 401, 403, 409, 422, 429.

### Unpublish a Product

`POST /education/v1/studio/products/{product_id}/unpublish`

Close new sales while preserving existing student entitlements. Requires
`Idempotency-Key`.

**Errors:** 401, 403, 404, 409, 429.

### Create a Bundle

`POST /education/v1/studio/bundles`

Create a bundle of your own products (single-leader vendor only). Requires
`Idempotency-Key`. Returns `201 Created`.

**Errors:** 400, 401, 403, 409, 429.

### Update a Bundle

`PATCH /education/v1/studio/bundles/{bundle_id}`

Update bundle metadata. Requires `Idempotency-Key` and `If-Match`.

**Errors:** 400, 401, 403, 409, 412, 429.

### Answer a Question

`POST /education/v1/studio/questions/{question_id}/answers`

Answer a student question on your product. Requires `Idempotency-Key`.

**Errors:** 400, 401, 403, 404, 409, 429.

### Get Sales Analytics

`GET /education/v1/studio/analytics/sales`
Sales summary with an optional paginated breakdown.

| Query parameter | Type | Description |
|-----------------|------|-------------|
| `period` | string | `day`, `week`, `month` (default), or `all_time` |
| `cursor`, `limit` | | See [Pagination](#pagination) |

**Errors:** 401, 403, 429.

### List Payout Statements

`GET /education/v1/studio/payout-statements`
Vendor accounts-payable statements with gross / deductions / net. Cursor
paginated.

**Errors:** 401, 403, 429.

#### Getting paid: payout profile & thresholds

Course earnings are an accounts-payable balance, **not a wallet** — you cannot
withdraw an arbitrary amount on demand. To receive money you must first
complete your **payout profile** during seller onboarding, and your accrued
net balance must reach the minimum threshold:

- **Required billing details:** legal entity type (individual or company), a
  **tax / ID number** — Turkish **T.C. Kimlik No** (11 digits) for individuals
  or **Vergi Kimlik No (VKN, 10 digits)** for companies — your **IBAN**, and,
  for international sellers, the bank **SWIFT/BIC** and payout currency. Turkish
  sellers also select an e-document type (e-SMM / e-Fatura).
- **Minimum payout threshold:** approximately **$20** (paid in the TRY
  equivalent) for Turkey-based sellers, and **$250** for international sellers.
  Once your net balance passes the threshold the payout process is initiated.
- **Schedule:** payouts are processed monthly, typically between the **20th and
  30th**.

Until the payout profile is complete and the threshold is met, earnings
continue to accrue but are not disbursed.

---

## Errors

Education API errors use a nested JSON `error` object. Use the HTTP status and
`error.code` for program decisions. `error.field_errors` is present on some
validation failures.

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

| Status | Meaning |
|--------|---------|
| 400 | Bad request / validation error |
| 401 | Missing or invalid session token |
| 403 | Authenticated but not allowed (not a leader, not the owner, no entitlement, or the account is suspended) |
| 404 | Not found |
| 409 | Conflict (duplicate, or state does not allow the operation) |
| 412 | Precondition failed — stale `If-Match` ETag |
| 422 | Unprocessable — request is well-formed but violates a business rule (e.g. checkout closed, refund outside window) |
| 429 | Rate limited — retry after backoff |
| 503 | Authentication or another required service is temporarily unavailable; retry without clearing the current session |

For `429`, honor `Retry-After` when supplied and use backoff with jitter. On
`412`, re-read the resource and reconcile your edits with the current version
before making a new request. On `409`, check `error.code` and the resource
state before retrying. For support requests, share the correlation ID and
redact Bearer tokens and signed URLs.
