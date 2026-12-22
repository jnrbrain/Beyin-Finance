# Strategy, backtest, and publishing

Use this flow to create a private strategy, simulate its results, and, if the
result qualifies, publish a Marketplace listing. Generation and backtest
launches spend credits. Newly approved support-program credits are held in a
separate `program_credits` balance and are used first for these operations while
unexpired; any remainder is charged to ordinary `beyin_credits`. A failed
operation refunds each portion to the balance it came from. Marketplace
subscriptions/renewals and AI chat use ordinary credits only. Legacy shared
balances are not migrated. Publishing makes a listing visible to others.

Use the two headers from [Quickstart](quickstart.md#verify-the-credential).
Paths below are relative to `https://api.beyinfinance.com`.

## 1. Generate a strategy

Send [`POST /user?request_type=strategy_generate`](endpoints.md#create-strategy)
with a unique `Idempotency-Key` header and a strategy body.

```json
{
  "strategy_name": "emaexample",
  "signal_mode": "signal_orders",
  "entry_condition": "Enter when EMA 9 crosses above EMA 21 on a closed candle",
  "tp_condition": "Take profit at 5% from entry",
  "sl_condition": "Stop at a 3% move against the entry"
}
```

Save the strategy name and idempotency key before sending the request. An
accepted generation starts in `generating` and reserves 1 credit from the
eligible balances. If the
response is interrupted, retry the same request with the same key and body.
If the inputs change, use a new key for the new operation.

Read [strategy detail](endpoints.md#get-strategy-detail) with the same
`strategy_name`. Show the current `phase` while `status` is `generating`. Once
`phase` is `completed`, continue to the estimate. If generation reaches
`failed` or `cancelled`, stop polling and keep the entry visible. Show
`last_error` or `capability_summary` when present. An in-progress generation
can be [cancelled](endpoints.md#cancel-strategy-generation).

To change the name shown in your account, use
[Edit Strategy](endpoints.md#edit-strategy) with `mode: "rename"` and the new
`display_name`. Continue sending the original `strategy_name` in strategy
and backtest requests.

## 2. Estimate and launch a backtest

Send [Estimate Cost](endpoints.md#estimate-cost) with your strategy and
instrument. Use `estimated_cost_credits`, `can_afford`, and
`within_runtime_budget` to decide whether to offer launch.

```json
{
  "strategy_name": "emaexample",
  "symbol": "BTCUSDT",
  "timeframe": "4h"
}
```

With these parameters, choose [Full Range Backtest](endpoints.md#full-range-backtest-for-marketplace)
if the result is intended for Marketplace publishing. For a specific date range,
use [Run Specified Range Backtest](endpoints.md#run-specified-range-backtest) for
one instrument or [Launch Portfolio Backtest](endpoints.md#launch-portfolio-backtest)
for several. Follow the parameters for the selected action. The launch reserves
1 credit per eligible instrument from unexpired program credits first, then
ordinary credits. Send a unique `Idempotency-Key` and keep
it with the request inputs. Save the returned `job_id` before starting
status polling.

## 3. Track and recover a job

Send [`POST /backtest?action=status`](endpoints.md#poll-status) with
`{"job_id":"<job_id>"}`. Use a bounded polling interval and back off when the
service asks you to wait.

| Status | What to show and do |
|--------|---------------------|
| `queued`, `running`, `scanning`, `merging` | Keep the job visible. Show `progress_pct` and per-instrument progress when available. |
| `completed` | Stop polling and open [Get Result](endpoints.md#get-result). |
| `failed`, `cancelled` | Stop polling. Keep the history entry and show the reason or refund information when returned. |

If the launch response is lost, retry within 24 hours with the original key
and inputs. If the key is unavailable, check
[Backtest History](endpoints.md#backtest-history) before launching again. Use
[Cancel a Backtest](endpoints.md#cancel-a-backtest) for a job you no longer need.
On HTTP `409` during cancellation, refresh its status to see whether the result
is being saved or is already available.

## 4. Publish a verified result

1. Wait for a completed full-history result for the same strategy. Open
   [Get Result](endpoints.md#get-result) with `result_view: "marketplace"`.
2. Select the instruments and confirm the listing terms. For an original
   result, omit `backtest_saved_revision` or send `0`. For a saved portfolio,
   send the exact `saved_revision` from the result and use its selected coins.
3. Submit [Publish Strategy](endpoints.md#publish-strategy) with the title to
   display as `public_name`, the result's `job_id` as `backtest_job_id`, and a
   fresh `Idempotency-Key`. The API checks result and coin eligibility.
   If the result is stale, reopen it and confirm the selection before resubmitting.

Display the returned `public_name` and retain `listing_id` for subsequent
listing actions. If the response is interrupted, retry within 24 hours with
the same key and inputs or check
[My Listings](endpoints.md#my-listings) for the listing.

My Listings shows each listed coin's latest scan outcome and the latest time
a signal was written to a subscriber's feed.

## 5. Subscribe and receive a signal

Switch to a second account with an active license. Open the public
[listing detail](endpoints.md#listing-detail) and check `listed_coins` and
`monthly_price_credits` before confirming the subscription. A publisher cannot
subscribe to their own listing.

Send [Subscribe](endpoints.md#subscribe) for the instruments the subscriber
wants to follow. A successful subscription activates signal delivery for those
coins and charges the first prepaid month at the listing price. A price of
zero means the subscription is free.

```json
{"listing_id": "lst_abc123", "selected_coins": ["BTC"]}
```

Inspect `active_coins`, `credits_charged`, and `bindings_created`, then check
[My Subscriptions](endpoints.md#my-subscriptions) for the saved subscription.
When the strategy emits a signal, read [Active Signals](endpoints.md#active-signals)
under the subscriber's credentials. An empty list is a valid result while the
strategy is waiting for its entry conditions. Pass `last_evaluated_key` back
unchanged while `has_more` is true, including after an empty filtered page.
Use [Signal History](endpoints.md#signal-history) for closed signals.
Use [Signal Detail](endpoints.md#signal-detail) to open one signal directly
from a notification's `position_key`, including after the signal closes.

Use the listing title for display and keep `listing_id`, `subscription_id`,
and the signal's `position_key` for their respective actions. Delivery follows
the selected coins and the prepaid period. [Unsubscribe](endpoints.md#unsubscribe)
turns off renewal while access continues until `expires_at`. If the subscribe
response is interrupted, check My Subscriptions before retrying.

## 6. Review a signal and manage any live order

The signal feed shows entry and exit levels from the strategy. Review the
account's tracked exchange activity in [Get Order History](endpoints.md#get-order-history).
A closed signal and a completed exchange order are separate records.

- **Market entry in the app.** The signed-in app can preview a Binance Spot
  long entry and submit it after confirmation. Use the current quote and
  quantity estimate from [Preview a Manual Signal Entry](endpoints.md#preview-a-manual-signal-entry).
  [Submit a Manually Approved Signal Entry](endpoints.md#submit-a-manually-approved-signal-entry)
  places the market buy. Any exit requires separate confirmation. These
  entry operations require the app session.
- **OCO exit for an existing Spot holding.** Preview the exit with
  [Preview Binance OCO Order](endpoints.md#preview-binance-oco-order) and show
  the returned quantity and TP/SL prices. After explicit confirmation,
  [Place Binance OCO Order](endpoints.md#place-binance-oco-order) submits the
  exit. A linked exit uses `order_source: "signal"` and sends the active
  signal's `position_key` as `signal_position_key`. The signal must use
  `signal_orders`. For a standalone exit use `order_source: "independent"`.
  A Developer API key needs `trade` to place or cancel an OCO.
- **Pending response.** Keep the same order idempotency key and check tracked
  orders and the linked exchange when the outcome is uncertain. Wait for
  reconciliation before making a new request for the same order.

The website's [API demo](https://beyinfinance.com/developers#api-demo) includes
guided workflows and editable examples from the public operation index. Compare
single-asset and portfolio results, follow a fictional listing from publishing
to subscription, or inspect individual requests such as orders and payments.
Edits update the request preview in your browser. Responses use sample data.
