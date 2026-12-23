---
description: Creating, uploading, selling, and getting paid for courses in Beyin Academy.
---

# Education: instructors

What a leader can do in the Leader Studio of the app and the website. These
operations need the session of a leader. API keys do not work.

The [Education API](education.md) page explains money, long lists, safe retries, and
errors.

```{page-operations}
```

## The way of a course

1. **Register as a seller.** Check your [seller status](#get-my-seller-status) and
   [complete the form](#start-the-seller-registration).
2. **Write.** [Create a product](#create-a-product), then
   [arrange the lessons](#arrange-the-lessons).
3. **Upload** the videos and files in [parts](#start-an-upload).
4. **Publish.** [Send it for review](#send-a-product-for-review).
5. **Support.** [Answer questions](#answer-a-question) from students.
6. **Earn.** Read your [sales](#get-my-sales) and
   [payouts](#list-my-payouts).

## Register as a seller

### Get my seller status

```{operation} GET /education/v1/seller/status
:access: education-leader
:summary: Shows what is still missing: contract, tax, e-document, bank, or identity.
```

### Start the seller registration

```{operation} POST /education/v1/seller/onboarding-sessions
:access: education-leader
:summary: Opens the seller registration.
```

## Products

### Create a product

```{operation} POST /education/v1/studio/products
:access: education-leader
:summary: Creates a draft of a course or a publication.
```

### Change a product

```{operation} PATCH /education/v1/studio/products/{product_id}
:access: education-leader
:summary: Changes the details of a product.
```

Needs the `If-Match` header.

### Arrange the lessons

```{operation} PUT /education/v1/studio/products/{product_id}/curriculum
:access: education-leader
:effect: Replaces all lessons of the draft
:summary: Replaces the complete lesson plan of a draft.
```

Send the complete plan, not only the changes. Needs the `If-Match` header.

### Send a product for review

```{operation} POST /education/v1/studio/products/{product_id}/submissions
:access: education-leader
:summary: Sends a fixed copy of the product to the reviewers.
```

### Stop selling a product

```{operation} POST /education/v1/studio/products/{product_id}/unpublish
:access: education-leader
:summary: Stops new sales. Students who bought it keep their access.
```

### Delete a product

```{operation} DELETE /education/v1/studio/products/{product_id}
:access: education-leader
:effect: Deletes the product for good
:summary: Deletes a product that nobody has bought.
```

| Path parameter | Type | Required | Description |
|----------------|------|----------|-------------|
| `product_id` | string | Yes | Your product without paid orders |

`409 has_paid_orders`: students bought this product. Contact support instead.

### Create a bundle

```{operation} POST /education/v1/studio/bundles
:access: education-leader
:summary: Combines several of your own products into one offer.
```

### Change a bundle

```{operation} PATCH /education/v1/studio/bundles/{bundle_id}
:access: education-leader
:summary: Changes the details of a bundle.
```

Needs the `If-Match` header.

## Upload files

A file is sent in parts, so a lost connection does not cost the whole upload:

1. [Start the upload](#start-an-upload).
2. [Get the addresses](#get-addresses-for-missing-parts) for the missing parts, up to 16 at a
   time.
3. Send each part to its address, then [report](#report-finished-parts) it.
4. [Finish the upload](#finish-an-upload). The platform checks and prepares the
   file.

### Start an upload

```{operation} POST /education/v1/studio/uploads
:access: education-leader
:summary: Registers a file and returns the rules for its parts.
```

### List my uploads

```{operation} GET /education/v1/studio/uploads
:access: education-leader
:summary: Lists your uploads, in pages.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `status` | string | No | `pending`, `uploading`, `processing`, `completed`, `failed`, or `aborted` |
| `cursor`, `limit` | string, integer | No | See [Long lists](education.md#long-lists) |

### Get addresses for missing parts

```{operation} POST /education/v1/studio/uploads/{upload_id}/part-urls
:access: education-leader
:summary: Returns an upload address for up to 16 missing parts.
```

Each address works for a short time and only for this upload. Keep the addresses out
of logs.

### Report finished parts

```{operation} POST /education/v1/studio/uploads/{upload_id}/part-receipts
:access: education-leader
:summary: Reports the parts that arrived. Repeating it is safe.
```

### Get the state of an upload

```{operation} GET /education/v1/studio/uploads/{upload_id}
:access: education-leader
:summary: Shows what has arrived on the server.
```

### Continue after an interruption

```{operation} POST /education/v1/studio/uploads/{upload_id}/reconcile
:access: education-leader
:summary: Compares the parts on the server with the plan after a crash or a lost connection.
```

### Finish an upload

```{operation} POST /education/v1/studio/uploads/{upload_id}/complete
:access: education-leader
:summary: Checks the file and starts its preparation.
```

### Prepare a file again

```{operation} POST /education/v1/studio/uploads/{upload_id}/processing-retries
:access: education-leader
:summary: Repeats a preparation that failed for a passing reason.
```

### Cancel an upload

```{operation} DELETE /education/v1/studio/uploads/{upload_id}
:access: education-leader
:effect: Cancels the upload
:summary: Cancels an upload. Repeating it is safe.
```

## Students and earnings

### Answer a question

```{operation} POST /education/v1/studio/questions/{question_id}/answers
:access: education-leader
:effect: Publishes an answer
:summary: Answers a question about your product.
```

### Get my sales

```{operation} GET /education/v1/studio/analytics/sales
:access: education-leader
:summary: Summarizes your sales for a period.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `period` | string | No | `day`, `week`, `month` (default), or `all_time` |
| `cursor`, `limit` | string, integer | No | See [Long lists](education.md#long-lists) |

### List my payouts

```{operation} GET /education/v1/studio/payout-statements
:access: education-leader
:summary: Lists each payout with the total, the deductions, and the amount you receive.
```

## How instructors are paid

Earnings from courses are a claim against Beyin Finance, not a wallet. You cannot
withdraw any amount at any time. A payout needs two things:

1. **A complete payout profile**, which you fill in when you register as a seller:
   - person or company
   - tax or ID number. In Turkey: T.C. Kimlik No (11 digits) for a person, Vergi
     Kimlik No (10 digits) for a company
   - IBAN. Outside Turkey also SWIFT/BIC and the currency
   - in Turkey, the type of electronic invoice (e-SMM or e-Fatura)
2. **Enough earnings**: about $20 for sellers in Turkey, paid in lira, and $250 for
   sellers in other countries.

Payouts run once a month, usually between the 20th and the 30th. Until both points
are met, your earnings keep adding up.
