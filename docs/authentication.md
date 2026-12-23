---
description: Which requests need a key, how to send it, and what each permission allows.
---

# Access and API keys

Every operation in the reference starts with a card. The **Access** line on that
card tells you which of these three cases applies.

| Access | What you send |
|--------|---------------|
| No key needed | Nothing. The operation returns public data. |
| API key or app session | Both key headers, as shown below. |
| Beyin Finance app or website only | You cannot call it with a key. Use the app or the website. |

## Send the key

Add two headers to the request. Use the values exactly as you received them.

```text
X-API-Key: <API_KEY>
X-API-Secret: <API_SECRET>
```

[Quickstart](quickstart.md#step-2-create-an-api-key) shows how to create a key.
[API keys](reference/api-keys.md) describes the key operations.

- Send both headers or neither. One header alone returns `401`.
- A wrong or revoked key returns `401`, also on operations that need no key. The
  API never treats a rejected key as a visitor.
- Do not mix a key with an app session. The API answers `400 mixed_auth_credentials`.

## Permissions

A new key can always read. You choose the other permissions when you create the
key. They are independent: `trade` does not include `write`.

| Permission | What it allows |
|------------|----------------|
| `read` | Read account data, market data, strategies, results, and previews |
| `write` | Change settings, cancel or delete strategies and backtests, save backtest settings, publish or close a listing, post in the community |
| `credits` | Create or edit strategies, start backtests, subscribe to a paid listing, use the AI chat |
| `trade` | Place and cancel Spot exit orders on your linked Binance account |

Give a key only the permissions your program uses. To change them, revoke the
key and create a new one. Keys created before permissions existed can only read.

If a permission is missing, the API answers `403` and names it:

```json
{
  "error": "The Developer API key lacks the required permission.",
  "code": "insufficient_api_key_scope",
  "required_scope": "credits"
}
```

## Operations closed to API keys

Some operations work only inside the app or the website. With a key they return
`403 first_party_auth_required`. They include creating and revoking keys,
payment history, privacy choices, and buying from a signal.

Registration, sign-in, and account linking also belong to the app and the
website. This reference leaves them out on purpose.

The [Education API](education.md) uses the signed-in session, not a key.

## Operations open to everyone

Public operations return market data, public listings, and public community
posts. Send them without key headers, or with a valid key if you want the answer
to include details about your account. A key needs the `read` permission here too.

[Get the public news preview](reference/news.md#get-the-public-news-preview)
is an exception: it refuses keys.

Public access has limits and can change with load. Do not count on a fixed speed.

## Connect Binance

Order and balance operations need a Binance API key linked to your Beyin Finance
account. You link it in the app or on the website, not through this API.

On the Binance side:

1. Allow **reading** and **Spot trading**.
2. Keep **withdrawals** off.
3. If the Binance key is limited to certain IP addresses, add `3.120.214.198`.
   Beyin Finance sends its Binance requests from this address.

## Keep the secret safe

- Store it in a secret manager or in environment variables on a server.
- Keep it out of browser code, mobile builds, links, source control, and logs.
- If it leaks, revoke the key first, then create a new one.
