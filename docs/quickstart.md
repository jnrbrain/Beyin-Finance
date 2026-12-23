---
description: Make a first request without a key, create a key, and check that it works.
---

# Quickstart

This page takes about five minutes. You read a live price without an account,
then create a key and read your own account.

You need a terminal. On Windows, open **PowerShell**. On macOS or Linux, open
**Terminal**. If words such as *request* or *API key* are new to you, read
[Key ideas](concepts.md) first.

## Step 1: Read a live price

This request asks for the current Bitcoin price. It needs no key and no account.

:::::{tab-set}
:sync-group: shell

::::{tab-item} macOS or Linux
:sync: bash

```bash
curl 'https://api.beyinfinance.com/tradingdata?request_type=market_quote&symbol=BTCUSDT&market=spot'
```
::::

::::{tab-item} Windows PowerShell
:sync: powershell

```powershell
Invoke-RestMethod 'https://api.beyinfinance.com/tradingdata?request_type=market_quote&symbol=BTCUSDT&market=spot'
```
::::
:::::

The answer contains these fields, among others:

| Name | Meaning |
|------|---------|
| `bid_price` | The highest price a buyer offers now |
| `ask_price` | The lowest price a seller accepts now |
| `timestamp` | The time of the quote, in milliseconds |

If you see these fields, you have made your first request. See
[Get a market quote](reference/market-data.md#get-a-market-quote) for the full answer.

## Step 2: Create an API key

A key lets your program read or change *your* account, so the API asks for one
on account requests.

1. Open [Settings on the website](https://beyinfinance.com/dashboard/settings)
   and go to **Developer API Key**. In the mobile app, open
   **Account → Settings → Developer API**.
2. Create a key. Leave only the `read` permission selected for now. You can
   create a new key with more [permissions](authentication.md#permissions) later.
3. Copy the key and the secret to a safe place. **The secret is shown once.**

:::{warning}
Treat the secret like a password. Keep it on a server or on your own computer.
Do not put it in a website, a mobile app, a link, a log, a screenshot, or a
support message. If someone else sees it, revoke the key in Settings.
:::

## Step 3: Check the key

Store the two values as environment variables, so they stay out of your code.
Then ask for your account details. This request costs nothing and changes nothing.

:::::{tab-set}
:sync-group: shell

::::{tab-item} macOS or Linux
:sync: bash

```bash
export BF_API_KEY='paste-your-key'
export BF_API_SECRET='paste-your-secret'

curl 'https://api.beyinfinance.com/user?request_type=account_info' \
  -H "X-API-Key: $BF_API_KEY" \
  -H "X-API-Secret: $BF_API_SECRET" \
  -H 'Content-Type: application/json' \
  -d '{}'
```
::::

::::{tab-item} Windows PowerShell
:sync: powershell

```powershell
$env:BF_API_KEY = 'paste-your-key'
$env:BF_API_SECRET = 'paste-your-secret'

Invoke-RestMethod 'https://api.beyinfinance.com/user?request_type=account_info' `
  -Method Post -ContentType 'application/json' -Body '{}' `
  -Headers @{ 'X-API-Key' = $env:BF_API_KEY; 'X-API-Secret' = $env:BF_API_SECRET }
```
::::
:::::

The key works when the answer contains `"ok": true` and your `plan`. If you get
an error, see [Troubleshooting](troubleshooting.md#the-key-does-not-work).

## Where to go next

| You want to | Read |
|-------------|------|
| Understand the words used here | [Key ideas](concepts.md) |
| Create and test a trading strategy | [From idea to live signal](strategy-backtest.md) |
| Find one operation | [All operations](operations.rst) |
| Connect an AI agent | [For AI agents](ai-agents.md) |
