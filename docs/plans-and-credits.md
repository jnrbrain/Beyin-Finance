---
description: What each plan includes, what costs credits, and how payments work.
---

# Plans and credits

A **plan** sets how much you can run. **Credits** pay for single actions, such as
a backtest.

## Plans

| Plan | Per month | Per year | Active strategies | Coins per strategy |
|------|-----------|----------|-------------------|--------------------|
| Starter | $10 | $60 | 1 | 1 |
| Plus | $20 | $120 | 2 | 5 |
| Pro | $50 | $300 | 5 | 10 |
| Investor | $100 | $600 | 10 | 20 |

Each purchase also adds credits to your account. New accounts can start one demo,
which uses the Investor limits.

Two actions need a Pro or Investor plan: live signals from a strategy that uses
several timeframes, and publishing such a strategy.

[Get platform settings](reference/platform.md#get-platform-settings) returns the
current prices and credits.

## What costs credits

| Action | Cost |
|--------|------|
| Create a strategy | 1 credit |
| Rewrite a strategy or revise it with AI | 1 credit |
| Start a backtest | 1 credit for each instrument with usable data |
| Send a message to the AI chat | 0.03 credits |
| Subscribe to a listing | The price of the listing for each 30 days |

Everything else is free, including reading results, recalculating a finished
backtest, and renaming a strategy. The length of a backtest does not change its
cost.

If a strategy or a backtest fails or you cancel it, the API returns its credits
once.

## Which balance pays

[Get account info](reference/account.md#get-account-info) returns up to three
balances:

| Field | Where it comes from | What it pays for |
|-------|---------------------|------------------|
| `beyin_credits` | Plans, rewards, and earnings | Everything |
| `program_credits` | An approved support program | Strategies and backtests |
| `redeem_program_credits` | A campaign code entered in the app | Strategies and backtests |

For strategies and backtests, the API uses `program_credits` first, then
`redeem_program_credits`, then `beyin_credits`. Expired program credits do not
count. A refund goes back to the balance that paid.

Subscriptions, renewals, and the AI chat use only `beyin_credits`.

Support program credits granted before the separate balance existed stay in
`beyin_credits`.

## Payments

You buy a plan in the app or on the website, not through this API.

| Where you buy | How it works |
|---------------|--------------|
| Website, by card (Shopier) | One payment for the period you choose. It does not renew. Buy again to continue. |
| Android app (Google Play) | A subscription. It renews until you cancel it in Google Play. |
| iPhone app (App Store) | A subscription. It renews until you cancel it in the App Store. |

**Card payments.** Open the [Beyin Finance store](https://www.shopier.com/beyinfinance),
choose the plan and the period, and write your six-character Beyin ID in the
order note. The note links the payment to your account. Keep the order email. If
the note is missing, support can match the payment by email.

**App stores.** The app links the purchase to your account, so there is no note
to write. The plan starts after the store confirms the payment. Renewals and
refunds change the plan on their own. An education product is a single purchase
and does not renew.

If card payment is not available for a while, the plan screens can show Binance
Pay instead.
