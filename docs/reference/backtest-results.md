---
description: Read a finished backtest, its trades, and try other settings without running it again.
---

# Read a backtest result

These operations work on a backtest with the status `completed`. They are free and
do not run the test again.

```{page-operations}
```

## Get the result

```{operation} POST /backtest?action=result
:access: key
:permission: read
:summary: Returns the figures, positions, and trades of a finished backtest.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `job_id` | string | Yes | The finished backtest |
| `result_view` | string | No | `saved` (default): your saved settings, if there are any. `immutable`: the first result. `marketplace`: the view used for publishing. |

```{request}
{"job_id": "1784936800_6a2326"}
```

**Response**

```json
{
  "action": "run",
  "job_id": "...",
  "coin": "BTC",
  "timeframe": "4h",
  "summary": {
    "total_signals": 15,
    "gain_count": 5,
    "loss_count": 2,
    "total_trades": 7,
    "win_rate": 71.43,
    "final_balance": 105.46,
    "total_return_pct": 5.46,
    "max_drawdown_pct": 10.45,
    "profit_factor": 1.38,
    "avg_profit_per_trade_pct": 0.76,
    "avg_signals_per_month": 0.79,
    "avg_win_return_pct": 4.97,
    "avg_loss_return_pct": -9.02,
    "best_trade_pct": 5.33,
    "worst_trade_pct": -10.45
  },
  "all_positions": [],
  "trades": [],
  "total_positions": 15,
  "total_trades": 7,
  "cost_credits": 1.0
}
```

| Name | Meaning |
|------|---------|
| `total_return_pct` | The gain or loss over the whole period, in percent |
| `final_balance` | The balance at the end |
| `max_drawdown_pct` | The largest fall from a peak, in percent |
| `win_rate` | The share of trades with a gain, in percent |
| `profit_factor` | All gains divided by all losses. Above 1 means a gain. |
| `total_signals`, `total_trades` | Signals found, and signals that became a trade |
| `avg_signals_per_month` | Signals for each month of 30.4375 days |
| `data_gap_count` | Positions without a clear end because of missing data |

If the answer is `202`, the result is still being prepared. Check the
[status](backtests.md#check-the-status) and ask again.

### Large results

If `history_paginated` is `true`, the answer leaves out `all_positions`. Read them
in pages with [List trades or signals](#list-trades-or-signals). If the rest is
still too large, the API answers `413 backtest_response_too_large`.

### Results of a portfolio

A portfolio adds these fields:

| Name | Meaning |
|------|---------|
| `coin_results` | The figures of each coin on its own |
| `per_coin_contribution` | The gain or loss of each coin inside the portfolio |
| `trades` | The first 500 trades. `trades_truncated` tells whether there are more. |
| `skipped_no_slot`, `skipped_coin_busy` | Signals skipped because all slots, or this coin, were in use |
| `max_concurrent_positions` | The most positions open at the same time |
| `initial_balance`, `buy_count`, `sell_count`, `avg_stop_loss_pct`, `avg_target_pct` | The settings and averages of the trades |
| `recommended_divide` | A suggested number of slots |

The suggestion tries several slot counts on the same signals. It picks the highest
`final_balance × (1 − max_drawdown / 200)`, which favours a high balance and a
small drawdown:

```json
{
  "recommended_divide": {
    "divide": 3,
    "final_balance": 214.2,
    "total_return_pct": 114.2,
    "max_drawdown_pct": 18.3,
    "max_concurrent_signals": 9,
    "candidates": [
      {
        "divide": 1,
        "total_return_pct": 80.1,
        "max_drawdown_pct": 31.0,
        "final_balance": 180.1,
        "total_trades": 42,
        "skipped_no_slot": 12
      }
    ],
    "method": "return_dd_score"
  }
}
```

### The view for publishing

With `result_view: "marketplace"`, `marketplace_view` tells what you get:

- `saved_portfolio`: your saved portfolio. Send its `saved_revision` when you
  publish.
- `original`: the first result.

An old saved version returns `409`. Open the backtest again and save it once more.

### Exit views

`summary.exit_scenarios` holds the same test with three ways to count a take
profit and two ways to fill a stop loss.
[Exits](../backtest-model.md#exits) explains them.

:::{dropdown} Fields of the exit views
| Name | Content |
|------|---------|
| `exit_scenarios.scenarios.body`, `.midpoint`, `.wick` | Figures and balance curve of each view, with slippage on the stop loss |
| `exit_scenarios.targeted_stop_scenarios.body`, `.midpoint`, `.wick` | The same with the stop loss filled at its own price |
| `tp_modes`, `stop_fill_models`, `default_stop_fill_model` | The available choices and the default |
| `source_timeframe`, `same_candle_policy` | `1m` and `stop_first` |

Each view reports `final_balance`, `total_return_pct`, `max_drawdown_pct`,
`profit_factor`, `win_rate`, the counts, the best, worst, and average trade,
`sharpe_ratio`, `sortino_ratio`, `calmar_ratio`, `expectancy_pct`, `exposure_pct`,
`avg_holding_hours`, and the longest series of gains and losses.

In `all_positions`, the lists `scenario_exit_times`, `scenario_exit_prices`,
`scenario_results`, and `scenario_close_types` follow the order of `tp_modes`.
`scenario_conflict_mask` marks the views in which the take profit and the stop loss
fell into the same minute: bit 0 is `body`, bit 1 is `midpoint`, bit 2 is `wick`.
A trade with such a case has `same_candle_conflict`.
:::

:::{dropdown} Fields of one trade
| Name | Content |
|------|---------|
| `signal_time`, `time` | The candle of the signal, and the simulated entry |
| `limit`, `requested_limit` | The take profit that was used, and the one the strategy asked for if the test had to change it |
| `exit_price`, `targeted_exit_price` | The fill price, and the planned stop price |
| `slippage_loss_pct`, `stop_fill_model` | What the slippage cost, and the model used |
| `close_type` | Why the position closed. `DATA_GAP` means that data was missing. |
| `open_details.reason` | The reason why a position has no clear end, for example `m1_data_gap` |
| `reserve_until_ts` | Until when a position without a clear end keeps its slot |
:::

:::{dropdown} Quality of the price data
`data_quality`, or `data_quality_by_coin` for several coins, can report
`available_start_ts`, `available_end_ts`, `incomplete_partitions`,
`estimated_missing_candles`, and `latest_candle_age_seconds`. The number of missing
candles is an estimate.

Results of older versions can lack some fields.
:::

## Get the result of one coin

```{operation} POST /backtest?action=coin_result
:access: key
:permission: read
:summary: Returns the result of one coin from a portfolio, as if it had been tested alone.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `job_id` | string | Yes | The finished portfolio |
| `coin` | string | Yes | The coin, such as `BTC` |

```{request}
{"job_id": "pf_1784936800_ab12cd", "coin": "BTC"}
```

The answer has the same form as [Get the result](#get-the-result) for one instrument.

## List trades or signals

```{operation} POST /backtest?action=result_trades
:access: key
:permission: read
:summary: Returns the trades or signals of a backtest in pages.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `job_id` | string | Yes | The finished backtest |
| `stream` | string | No | `trades` (default): positions that were opened. `signals`: these and the skipped signals. |
| `coin` | string | No | Only this coin |
| `offset` | integer | No | The first row, counted from 0. Default 0. |
| `limit` | integer | No | Rows per page, 1 to 200. Default 100. |
| `sort_by` | string | No | `time` or `profit_pct`. The whole list is sorted before it is split into pages. |
| `sort_descending` | boolean | No | `true` (default) for newest or highest first |
| `tp_mode` | string | No | `body`, `midpoint`, or `wick` |
| `stop_fill_model` | string | No | `slippage_included` or `targeted_stop`. Works together with `tp_mode`. |

```{request}
{
  "job_id": "1784936800_6a2326",
  "offset": 0,
  "limit": 100,
  "stream": "trades",
  "sort_by": "profit_pct",
  "sort_descending": false
}
```

**Response**

```json
{
  "action": "result_trades",
  "job_id": "1784936800_6a2326",
  "offset": 0,
  "limit": 100,
  "total": 2450,
  "has_more": true,
  "trades": []
}
```

- This operation counts rows instead of using a cursor. For the next page, add the
  number of rows you received to `offset`. Start again at 0 when you change the
  sort order.
- The first page of trades includes `first_trade_ts` and `last_trade_ts`, the times
  of the first and last trade of the whole list. They are `null` if no trade has a
  time.
- To read the trades of settings you tried in
  [Try other settings](#try-other-settings), send the same fields
  here: `divide`, `position_mode`, `fixed_amount`, `risk_pct`, `initial_balance`,
  `leverage`, `portfolio_selection`, `selected_coins`, `allow_same_coin`,
  `single_coin_slots`, or `independent_coin`, together with `tp_mode` and
  `stop_fill_model`.

**Errors**

- `409`: an old backtest does not contain the data for this view.
- `409 incomplete_portfolio_signal_history`: the portfolio cannot be calculated
  again because signals are missing.
- `backtest_history_unavailable`: the stored trades are missing.
- `503 backtest_history_temporarily_unavailable`: try again later.

## Try other settings

```{operation} POST /backtest?action=resimulate_divide
:access: key
:permission: read
:effect: Reads data. With save set to true it stores the settings and needs write
:summary: Calculates a finished backtest again with other slots, sizes, coins, or leverage.
```

The entries and exits stay the same. Only the way the balance is used changes. This
is a preview, unless you send `save: true`.

**What do you want to change?**

| Goal | Send |
|------|------|
| Other slots, size, or leverage for the whole backtest | The fields from the table below |
| A portfolio from some of the coins | `portfolio_selection: true` and `selected_coins` |
| Several positions at a time in a test with one coin | `single_coin_slots: true` and `divide` |
| Other slots for one coin of a larger test | `single_coin_slots: true` and `independent_coin` |

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `job_id` | string | Yes | The finished backtest |
| `divide` | integer | No | The number of slots. Default 1. |
| `position_mode` | string | No | The size of each position: `compound` (default) uses the balance divided by the slots, `fixed` a fixed amount, `risk_pct` a share of the balance at risk |
| `fixed_amount` | number | For `fixed` | The amount for each position. A signal is skipped if the balance is too low. |
| `risk_pct` | number | For `risk_pct` | How much of the free balance a stop loss may cost, 0.1 to 100 percent |
| `initial_balance` | number | No | The starting balance |
| `leverage` | integer | No | 1 to 125 for Futures. Spot always uses 1. |
| `portfolio_selection` | boolean | No | `true` to build a portfolio from `selected_coins` |
| `selected_coins` | string[] | For a portfolio | Coins of the test with a positive return |
| `allow_same_coin` | boolean | No | `true` to allow several positions in the same coin |
| `single_coin_slots` | boolean | No | `true` to allow several positions in a test with one coin |
| `independent_coin` | string | No | The coin to calculate on its own |
| `eligibility_mode` | string | No | `strict` refuses coins without a positive return. Requests with an API key always work this way. |

```{request}
{
  "job_id": "1784936800_6a2326",
  "divide": 3,
  "position_mode": "compound",
  "initial_balance": 1000,
  "leverage": 5
}
```

Size and leverage fields you leave out keep the settings of the backtest.

The slots have an upper limit: the most positions that were ever open at the same
time, and never more than 20. The answer tells you the limit
(`max_portfolio_slots` or `single_coin_max_slots`) and the number that was used
(`divide`). `peak_portfolio_slots` shows the peak before the limit of 20.
`skip_reason_counts` counts the skipped signals by reason: `no_slot`, `coin_busy`,
`low_balance`, `open_unclosed`, and `invalid`.

For a portfolio, a higher `divide` is reduced to the limit. For one coin, it is
refused.

**Errors**

- `400`: a selected coin has no positive return, or a field is not valid.
- `409 incomplete_portfolio_signal_history`: signals are missing, so the portfolio
  cannot be calculated.

:::{note}
A size by risk is an estimate. A gap in the data or a worse fill price can cost more
than planned. The model never counts a loss above the full amount of a position.
:::

### Compare slots or coins

Add `analysis_mode` to the same request. The answer compares and saves nothing.

| `analysis_mode` | Question | Also send |
|-----------------|----------|-----------|
| `slot_ranking` | How many slots gave the highest return? | `portfolio_selection` or `single_coin_slots`, and your settings |
| `coin_impact` | What changes if I add or remove a coin? | `portfolio_selection`, `selected_coins`, and `impact_coin` |

`slot_ranking` returns `best_divide`, `max_slots`, and one entry in `candidates` for
each number of slots. Each entry reports `divide`, `final_balance`,
`total_return_pct`, `max_drawdown_pct`, `total_trades`, and `skipped_count`. With
equal returns, the smaller drawdown wins, then the
smaller number of slots.

`coin_impact` removes `impact_coin` if it is in `selected_coins`, and adds it if it
is not. The answer contains `baseline`, `candidate`, and `change`, the difference in
percentage points. `comparable` is `false` if the number of slots had to change.
`recommend_removal` is `true` only if the return rises and the drawdown does not.

If the comparison takes too long, the API answers
`503 portfolio_analysis_unavailable` without a partial result.

### Save the settings

Send `save: true` and `expected_revision`, the `saved_revision` from the last
result, or `0` the first time. Saving needs the `write` permission.

| Send | What is saved |
|------|---------------|
| `portfolio_selection: true` | The portfolio, as the main result |
| `single_coin_slots: true` | The slots and leverage of a test with one coin |
| `single_coin_slots: true` with `independent_coin` | The settings of this coin only |

The answer contains `saved: true`, `saved_settings`, and the new `saved_revision`.
From then on, the result and the list of backtests show the saved version. The first
result stays available with `result_view: "immutable"`.

- `409`: the backtest was saved elsewhere in the meantime. Read the result again.
- `409`: a coin of your saved portfolio would no longer have a positive return.
  Save the portfolio without this coin first.
- Repeating the same save is safe.
- Saving does not change a listing that is already published.

## Compare periods (walk-forward)

```{operation} POST /backtest?action=walk_forward
:access: key
:permission: read
:summary: Splits the test into periods, to show whether the result is steady over time.
```

A strategy that gains in only one of the periods may depend on a special phase of
the market.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `job_id` | string | Yes | The finished backtest |
| `wf_windows` | integer | No | The number of periods, 2 to 20. Default 4. |

```{request}
{"job_id": "1784936800_6a2326", "wf_windows": 4}
```

## Test the role of luck (Monte Carlo)

```{operation} POST /backtest?action=monte_carlo
:access: key
:permission: read
:summary: Mixes the order of the trades many times, to show how much the result depends on luck.
```

The same request always gives the same answer.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `job_id` | string | Yes | The finished backtest |
| `mc_runs` | integer | No | The number of repetitions, 100 to 5,000. Default 1,000. |

```{request}
{"job_id": "1784936800_6a2326", "mc_runs": 1000}
```
