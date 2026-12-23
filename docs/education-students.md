---
description: Buying, learning, reviews, refunds, and certificates in Beyin Academy.
---

# Education: students

What a signed-in student can do in the app and on the website. These operations need
the session of the person. API keys do not work.

The [Education API](education.md) page explains money, long lists, safe retries, and
errors.

```{page-operations}
```

## The way of a student

1. **Find** a product in the [catalog](education.md#list-the-catalog).
2. **Buy** it with a [checkout](#start-a-checkout), then check the
   [order](#get-an-order).
3. **Learn** from the [library](#list-my-library). [Resume](#get-my-last-position) shows
   the last position.
4. **Take part** with [questions](#ask-a-question) and a
   [review](#write-or-change-my-review).
5. **Finish** with a [certificate](#request-a-certificate) that anyone can
   [verify](education.md#verify-a-certificate).
6. **Change your mind** with a [refund request](#request-a-refund) within 15
   days.

## Buy

### Start a checkout

```{operation} POST /education/v1/checkouts
:access: education-session
:effect: Starts a purchase
:summary: Starts the purchase of a product.
```

Look at `data.action` in the answer before you send the person to the payment. If
`mode` is `unavailable`, the checkout cannot continue.

If the answer is lost, send the same request again: same `Idempotency-Key`, product,
price version, and store. You get the same order, with
`Idempotent-Replayed: true`.

- `409`: the request is a duplicate, or the key was used with other content.
- `422`: the product cannot be bought now.

### Get an order

```{operation} GET /education/v1/orders/{order_id}
:access: education-session
:summary: Shows whether an order is paid and the product is unlocked.
```

Read it after the checkout until the payment is confirmed. `404`: the order does not
exist or is not yours.

### Request a refund

```{operation} POST /education/v1/orders/{order_id}/refund-requests
:access: education-session
:effect: Sends a refund request
:summary: Requests a refund within 15 days of the purchase.
```

- `409`: a request already exists.
- `422`: the time is over, or the order cannot be refunded.

### Get a refund request

```{operation} GET /education/v1/orders/{order_id}/refund-requests/{refund_request_id}
:access: education-session
:summary: Shows the status of your refund request.
```

## Learn

### Get my learning summary

```{operation} GET /education/v1/me/dashboard
:access: education-session
:summary: Counts the products you started and finished.
```

### List my library

```{operation} GET /education/v1/me/library
:access: education-session
:summary: Lists every product you have, with its status.
```

### Get my last position

```{operation} GET /education/v1/me/enrollments/{product_id}/resume
:access: education-session
:summary: Returns the lesson and the position where you stopped.
```

`403`: you do not have this product.

### Get my progress

```{operation} GET /education/v1/me/enrollments/{product_id}/progress
:access: education-session
:summary: Returns your progress in one product.
```

`403`: you do not have this product.

### Start a video

```{operation} POST /education/v1/products/{product_id}/playback-sessions
:access: education-session
:summary: Opens a protected video and returns access data that is valid for a short time.
```

Visitors can play previews without signing in. `403`: you do not have this product.

### Report playback

```{operation} POST /education/v1/playback-sessions/{session_id}/events
:access: education-session
:summary: Reports play, pause, seek, and speed changes in order.
```

The server calculates the progress from these reports. It does not accept a
percentage from the program. `409`: a report is out of order or was sent twice.

### End a video

```{operation} DELETE /education/v1/playback-sessions/{session_id}
:access: education-session
:effect: Saves the last position
:summary: Closes the video and saves the last position. Repeating it is safe.
```

### Save my reading position

```{operation} PUT /education/v1/me/enrollments/{product_id}/reading-progress
:access: education-session
:summary: Saves the position in a PDF or an article.
```

### Switch to a newer version of a course

```{operation} POST /education/v1/me/enrollments/{product_id}/revision-adoptions
:access: education-session
:summary: Continues the course with its newer lessons.
```

This is your choice. It needs the `If-Match` header. `412`: your copy is old, so read
the progress again.

## Take part

### Ask a question

```{operation} POST /education/v1/products/{product_id}/questions
:access: education-session
:effect: Publishes a question
:summary: Asks the instructor a question about a product you have.
```

### Mark a question as solved

```{operation} PATCH /education/v1/questions/{question_id}
:access: education-session
:summary: Changes the state of your question.
```

### Write or change my review

```{operation} PUT /education/v1/products/{product_id}/reviews/me
:access: education-session
:effect: Publishes a review
:summary: Saves your rating and comment for a product you have.
```

### Delete my review

```{operation} DELETE /education/v1/products/{product_id}/reviews/me
:access: education-session
:effect: Deletes your review
:summary: Removes your review.
```

## Certificates

### Request a certificate

```{operation} POST /education/v1/me/certificates
:access: education-session
:effect: Creates a certificate
:summary: Creates the certificate of a course you finished.
```

The answer contains the public code that others use to
[verify](education.md#verify-a-certificate) it.

- `403`: the course is not finished.
- `409`: the certificate already exists.

### List my certificates

```{operation} GET /education/v1/me/certificates
:access: education-session
:summary: Lists your certificates, in pages.
```
