---
description: Create a strategy from plain words, read it, edit it, restore an older version, or delete it.
---

# Strategies

A strategy is a trading rule in your account. You write the rule in plain words,
and the API turns it into a program that can be tested and run on live prices.

```{page-operations}
```

## Create a strategy

```{operation} POST /user?request_type=strategy_generate
:access: key
:permission: credits
:cost: 1 credit, returned if it fails
:summary: Creates a strategy from your description.
```

Send an `Idempotency-Key` header, so a repeated request does not create or charge
twice. See [Safe retries](../requests.md#safe-retries).

### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | A permanent name: 4 to 20 lowercase letters and digits, with at least one letter. No spaces. Unique only within the authenticated user's account. |
| `signal_mode` | string | Yes | `signal_orders`: entry and exit. `signal_only`: entry only. |
| `entry_condition` | string | Yes | When to enter, in your own words. Up to 5,000 characters. |
| `tp_condition` | string | For `signal_orders` | When to take profit. Up to 2,000 characters. |
| `sl_condition` | string | For `signal_orders` | When to stop the loss. Up to 2,000 characters. |
| `market_type` | string | No | The market of your live signals: `spot` (default) or `futures` (3× leverage). A backtest can use another market. |

```{request}
:headers: Idempotency-Key: 9ed15c1e-5b0a-4f0e-8a43-2f6f1f0b7c11

{
  "strategy_name": "emacross",
  "signal_mode": "signal_orders",
  "entry_condition": "EMA 9 crosses above EMA 21 on a closed candle",
  "tp_condition": "Take profit at 5% from entry",
  "sl_condition": "Stop below the lowest low of the last 20 completed candles"
}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "strategy_name": "emacross",
    "version": 1,
    "signal_mode": "signal_orders",
    "status": "generating",
    "generation_id": "8d74f...",
    "idempotency_key": "9ed15...",
    "idempotent_replay": false,
    "cost_upfront": 1.0,
    "cost_refunded_on_failure": 1.0
  }
}
```

The strategy is not ready yet. Read [Get a strategy](#get-a-strategy)
until `status` changes from `generating`.

### Write a clear rule

- Describe long and short entries separately if you want both.
- Say "on a closed candle" if the rule must wait for the end of the candle.
- Give an exit as a percentage ("5% from entry") or from past candles ("below the
  lowest low of the last 20 candles"). The API calculates the exit prices again
  for each signal.
- A strategy has one entry, one take profit, and one stop loss.
- The rule can look back up to 1,000 candles in each timeframe.
- Write in any language.

With `market_type: "spot"`, live signals skip short entries. Choose `futures` to
receive them. The entry rule decides the direction, which you find later in
`direction_mode`: `only_long`, `only_short`, or `both_sides`.

**Errors**

- `400`: a field is missing or not valid.
- `402`: not enough credits.
- `403`: your plan does not include strategies.
- `409`: a strategy with this name exists, or the idempotency key was used with
  other fields (`idempotency_conflict`).
- `422 strategy_capability_unsupported`: the rule cannot be built. `reason_code`
  names the reason, for example `LOOKAHEAD` for a rule that needs future prices.
  The answer explains the limit and suggests a change.
- `429 strategy_generation_in_progress`: too many strategies are being created at
  the same time. Wait for `Retry-After`.

A new strategy is private. To offer it to others, see
[Publish a listing](marketplace-publishing.md#publish-a-listing).

## Get a strategy

```{operation} POST /user?request_type=strategy_detail
:access: key
:permission: read
:summary: Returns the rule, status, and version of one strategy.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | The permanent name of the strategy |

```{request}
{"strategy_name": "emacross"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "strategy_name": "emacross",
    "display_name": "EMA Trend Takibi",
    "status": "active",
    "version": 3,
    "signal_mode": "signal_orders",
    "direction_mode": "only_long",
    "direction_agnostic": false,
    "entry_condition": "EMA 12 crosses above EMA 26",
    "tp_condition": "Price reaches +5%",
    "sl_condition": "Price drops -3%",
    "visibility": "private",
    "credits_per_signal": 0,
    "public_coins": [],
    "candle_count": 32,
    "live_compatible": true,
    "capability_status": "SUPPORTED_EXACT",
    "capability_tags": [],
    "capability_summary": "",
    "capability_suggestion": "",
    "created_at": 1784000000,
    "updated_at": 1784900000
  }
}
```

| Name | Meaning |
|------|---------|
| `status` | `generating`, `active`, `failed`, or `cancelled` |
| `phase`, `last_error` | The current step while the strategy is being created, and the reason if it failed |
| `display_name` | The name to show to people. Keep using `strategy_name` in requests. |
| `direction_mode` | `only_long`, `only_short`, or `both_sides`. Empty for some older versions. |
| `capability_status` | How well the API could build the rule. See below. |
| `capability_summary`, `capability_suggestion` | What was limited, and a change you can send to [Edit a strategy](#edit-a-strategy) |
| `live_compatible` | `false` means that the strategy looks back too far for live signals. It may still work in a backtest. |

### Did the API understand the rule?

| `capability_status` | Meaning |
|---------------------|---------|
| `SUPPORTED_EXACT` | The rule was built as written |
| `SUPPORTED_APPROX` | The rule was built with an approximation |
| `AMBIGUOUS` | The rule can be read in more than one way |
| `CONTRADICTORY` | Parts of the rule exclude each other |
| `UNSUPPORTED_DATA` | The rule needs data that is not available |
| `UNSUPPORTED_EXIT` | The exit rule is not possible |
| `LOOKAHEAD` | The rule needs future prices |
| `LIVE_CANDLE_LIMIT` | The rule looks back more than 1,000 candles |
| `RUNTIME_LIMIT` | The rule takes too long to calculate |

`SUPPORTED_EXACT` is the model's classification, not an independent proof that the
program matches every word. Read the conditions and look at the backtest signals
before you rely on a strategy.

### One or several timeframes

`timeframe_mode` tells how many timeframes the rule uses.

- `single_timeframe`: you choose the timeframe when you start a backtest.
- `multi_timeframe`: the rule fixes them. The list runs from short to long.

```json
{
  "timeframe_mode": "multi_timeframe",
  "timeframes": ["15m", "1h"],
  "candle_counts": {"15m": 120, "1h": 60},
  "timeframe": "15m"
}
```

For a rule with several timeframes, send the first one as `timeframe` in estimates
and backtests. Another value returns `400 strategy_timeframe_mismatch`. Live
signals and publishing need a Pro or Investor plan in this case.

**Errors**

- `400`: the name is missing.
- `404`: you have no strategy with this name.

## Edit a strategy

```{operation} POST /user?request_type=strategy_edit
:access: key
:permission: credits
:cost: Free to rename. 1 credit for a new version
:effect: Renames a strategy or creates a new version
:summary: Changes the shown name or the rule of a strategy.
```

Choose one `mode` for each request.

| `mode` | What it does | Send |
|--------|--------------|------|
| `rename` | Changes only the shown name. Free, at once. | `display_name` |
| `rewrite` | Builds the strategy again from new conditions | `entry_condition`, and for `signal_orders` also `tp_condition` and `sl_condition` |
| `ai_revise` | Changes the current version as you describe | `revision_prompt` |

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | The permanent name of your strategy |
| `mode` | string | No | `rename`, `rewrite`, or `ai_revise` |
| `display_name` | string | For `rename` | The new shown name, 1 to 64 characters, on one line |
| `entry_condition` | string | For `rewrite` | The new entry rule |
| `tp_condition` | string | With `sl_condition` | The new take-profit rule |
| `sl_condition` | string | With `tp_condition` | The new stop-loss rule |
| `revision_prompt` | string | For `ai_revise` | What to change, 20 to 2,000 characters |

```{request}
:title: Example: rename
{"strategy_name": "emacross", "mode": "rename", "display_name": "EMA Trend Takibi"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "strategy_name": "emacross",
    "display_name": "EMA Trend Takibi",
    "mode": "rename",
    "version": 2,
    "status": "active",
    "credits_charged": 0
  }
}
```

```{request}
:title: Example: change with AI
:headers: Idempotency-Key: a198e0c2-41c7-4c0b-9a55-0f6d2b7e3d90

{
  "strategy_name": "emacross",
  "mode": "ai_revise",
  "revision_prompt": "Tighten the stop-loss and add a volume filter to the entry."
}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "strategy_name": "emacross",
    "version": 3,
    "status": "generating",
    "generation_id": "302bc...",
    "idempotency_key": "a198e...",
    "idempotent_replay": false,
    "copiers_cancelled": true
  }
}
```

- `rewrite` and `ai_revise` create the next version. Older versions stay
  available. See [List the versions of a strategy](#list-the-versions-of-a-strategy).
- Send an `Idempotency-Key` with `rewrite` and `ai_revise`.
- A rename does not change the title of a published listing.
- You cannot change the rule of a strategy that has a listing, even after you
  close the listing. The API answers `409 marketplace_strategy_retained`. Create a
  new strategy instead.

**Errors when you rename**

- `400 invalid_display_name`: the name is empty, too long, or has a line break.
- `404`: you have no strategy with this name.
- `409 strategy_rename_conflict`: the strategy is being created or was changed at
  the same time. Read it again.
- `503 strategy_rename_unavailable`: try again later.

## List the versions of a strategy

```{operation} POST /user?request_type=strategy_versions
:access: key
:permission: read
:summary: Lists all versions of a strategy.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | The permanent name of the strategy |

```{request}
{"strategy_name": "emacross"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "strategy_name": "emacross",
    "current_version": 3,
    "versions": [
      {
        "version": 1,
        "created_at": 1784000000,
        "status": "available"
      },
      {
        "version": 2,
        "created_at": 1784500000,
        "status": "available"
      },
      {
        "version": 3,
        "created_at": 1784900000,
        "status": "generating"
      }
    ]
  }
}
```

`status` is `available` when you can restore the version, `generating` while it is
being created, and `not_found` when its program is missing.

## Restore an older version

```{operation} POST /user?request_type=strategy_rollback
:access: key
:permission: write
:effect: Replaces the current version of the strategy
:summary: Restores an older version as a new version.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | The permanent name of the strategy |
| `target_version` | number | Yes | The version to restore |

```{request}
{"strategy_name": "emacross", "target_version": 2}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "strategy_name": "emacross",
    "new_version": 4,
    "rolled_back_to": 2,
    "visibility": "private",
    "credits_per_signal": 0,
    "marketplace_subscriptions_cancelled": 3
  }
}
```

A strategy with a listing cannot be rolled back, even after you close the listing.
The API answers `409 marketplace_strategy_retained`.

## Stop creating a strategy

```{operation} POST /user?request_type=strategy_cancel
:access: key
:permission: write
:cost: Free. The credit comes back
:effect: Stops the creation of a strategy
:summary: Stops a strategy that is still being created.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | The strategy with the status `generating` |

```{request}
{"strategy_name": "emacross"}
```

The strategy stays in your list as `cancelled`.

## Delete a strategy

```{operation} POST /user?request_type=strategy_delete
:access: key
:permission: write
:effect: Deletes the strategy for good
:summary: Deletes a strategy. You cannot undo this.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | The permanent name of the strategy |
| `confirmation` | string | Yes | The same name again. Ask the person to type it. |

```{request}
{"strategy_name": "emacross", "confirmation": "emacross"}
```

**Response**

```json
{
  "ok": true,
  "data": {"strategy_name": "emacross", "deleted": true, "deleted_objects": 8}
}
```

- Cancel a strategy that is still being created before you delete it.
- Close and delete its Marketplace listings first.
- If a listing ever had a subscriber or a signal, the strategy and its backtest
  stay protected and cannot be deleted.

**Errors**

- `400`: the name is missing, or `confirmation` does not match.
- `404`: you have no strategy with this name.
- `409`: a listing still uses this strategy.
- `503`: the API could not finish. Nothing was deleted.

## Set the visibility of a strategy

```{operation} POST /user?request_type=strategy_visibility
:access: key
:permission: write
:summary: Changes an older visibility setting. To publish, use a listing instead.
```

This setting comes from an earlier version of the platform. To offer a strategy to
others, use [Publish a listing](marketplace-publishing.md#publish-a-listing) and
[Close a listing](marketplace-publishing.md#close-a-listing).

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `strategy_name` | string | Yes | The permanent name of the strategy |
| `visibility` | string | Yes | `private` or `public` |
| `timeframe` | string | For `public` | The timeframe, such as `4h` |
| `coins` | string[] | For `public` | The coins to list |
| `credits_per_signal` | number | No | An older price field. Default `0`. Listings use a monthly price. |

```{request}
{
  "strategy_name": "emacross",
  "visibility": "public",
  "credits_per_signal": 0.5,
  "timeframe": "4h",
  "coins": ["BTC", "ETH", "SOL"]
}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "strategy_name": "emacross",
    "visibility": "public",
    "credits_per_signal": 0.5,
    "timeframe": "4h",
    "eligible_coins": ["BTC", "ETH"],
    "rejected_coins": {"SOL": "negative_return"}
  }
}
```

`public` needs a finished [full-history backtest](backtests.md#run-on-full-history).
Coins without a positive return appear in `rejected_coins`.

**Errors**

- `400`: there is no full-history backtest, no coin has a positive return, or a
  field for `public` is missing.
