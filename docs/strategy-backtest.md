---
description: Create a strategy, test it, publish it, and follow its signals, step by step.
---

# From idea to live signal

This guide follows one example: buy when a 9-period average crosses above a
21-period average, and test the rule on Bitcoin.

You need a key with the `read`, `write`, and `credits` permissions. Steps 1 and 2
spend one credit each. Steps 4 to 6 are optional.

## Step 1: Create the strategy

Describe the entry, the take profit, and the stop loss in your own words. You can
write in any language.

```json
{
  "strategy_name": "emaexample",
  "signal_mode": "signal_orders",
  "entry_condition": "Enter when EMA 9 crosses above EMA 21 on a closed candle",
  "tp_condition": "Take profit at 5% from entry",
  "sl_condition": "Stop at a 3% move against the entry"
}
```

Send this body to [Create a strategy](reference/strategies.md#create-a-strategy) with
an `Idempotency-Key` header. Save the name and the idempotency key before you send
the request.

Creating a strategy takes a while. Read
[Get a strategy](reference/strategies.md#get-a-strategy) from time to time and
look at `status`:

| `status` | What to do |
|----------|------------|
| `generating` | Wait. `phase` shows the current step. |
| `active` | The strategy is ready. Go to step 2. |
| `failed` | Read `last_error` or `capability_summary`. The credit comes back. |
| `cancelled` | You stopped it. The credit comes back. |

Read the conditions in the answer before you go on. Check that they say what you
meant.

## Step 2: Test it on past prices

First ask for the cost with [Estimate the cost](reference/backtests.md#estimate-the-cost).
This is free.

```json
{
  "strategy_name": "emaexample",
  "symbol": "BTCUSDT",
  "timeframe": "4h"
}
```

Go on if `can_afford` and `within_runtime_budget` are both `true`. Then choose how
to run the test:

| You want | Operation |
|----------|-----------|
| All available history, for example to publish later | [Run on full history](reference/backtests.md#run-on-full-history) |
| Certain dates, one instrument | [Run on chosen dates](reference/backtests.md#run-on-chosen-dates) |
| Several instruments that share one balance | [Run a portfolio](reference/backtests.md#run-a-portfolio) |

Send an `Idempotency-Key` here too, and save the `job_id` from the answer.

## Step 3: Wait for the result

Send the `job_id` to [Check the status](reference/backtests.md#check-the-status).
Once every five seconds is enough.

| `status` | What to do |
|----------|------------|
| `queued`, `running`, `scanning`, `merging` | Wait. `progress_pct` shows the progress. |
| `completed` | Open the result. |
| `failed`, `cancelled` | Stop. The credits come back. |

[Get the result](reference/backtest-results.md#get-the-result) returns the total
return, the win rate, the maximum drawdown, and every trade.
[How a backtest works](backtest-model.md) explains how these figures are
calculated.

If the answer to the launch was lost, send the same request again with the same
idempotency key within 24 hours. You get the first job, not a second one.

## Step 4: Publish the strategy

You can publish a result when all of these are true:

- The test used the full history.
- The total return is positive.
- At least one coin has a positive return and at least 30 trades.

Open the result with `result_view` set to `marketplace`. Then send
[Publish a listing](reference/marketplace-publishing.md#publish-a-listing) with the
title, the price, the coins, and the `job_id`. The API checks the result again
and leaves out the coins that do not qualify.

If you saved a portfolio version of the result, also send its `saved_revision` as
`backtest_saved_revision`.

Save the `listing_id` from the answer. [List my listings](reference/marketplace-publishing.md#list-my-listings)
shows the latest scan of each coin and the subscriber count.

## Step 5: Subscribe and read signals

You cannot subscribe to your own listing. Use a second account with an active
plan, demo, or gift.

1. Open the [listing](reference/marketplace.md#get-listing-detail). Check
   `listed_coins` and `monthly_price_credits`.
2. Send [Subscribe](reference/marketplace.md#subscribe). It charges the first 30
   days. A price of `0` is free.
3. Read [List open signals](reference/signals.md#list-open-signals). An empty list is
   normal until the rule is met.

[Unsubscribe](reference/marketplace.md#unsubscribe) stops the renewal. The signals
continue until `expires_at`.

## Step 6: Act on a signal

A signal is information. It does not place an order, and a closed signal does not
mean that an order was filled. The [order history](reference/orders.md#list-my-orders)
shows what happened on the exchange.

**Buying from a signal** works only in the app. The app shows a preview, and you
confirm the purchase there.

**Selling a coin you hold** works through the API with an OCO order, which holds
a take profit and a stop loss together. The key needs the `trade` permission:

1. Send [Preview an OCO order](reference/orders.md#preview-an-oco-order). It
   returns the quantity and prices that Binance accepts.
2. Show these values to the person and ask for a clear yes.
3. Send [Place an OCO order](reference/orders.md#place-an-oco-order) with the
   same values and an idempotency key.

If the outcome is unclear, do not send a new order. Follow
[An order has an unclear status](troubleshooting.md#an-order-has-an-unclear-status).
