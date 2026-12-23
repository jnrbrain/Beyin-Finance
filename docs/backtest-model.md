---
description: The rules behind a backtest - prices, entries, exits, costs, and gaps in the data.
---

# How a backtest works

A backtest replays past prices and asks your strategy at each step whether it
would enter. This page explains the rules, so you can judge a result.

:::{important}
A backtest is a simulation of the past. Real trades meet other prices, delays, and
fees. A good result does not promise a gain.
:::

## Prices

The test reads one-minute candles and builds every other timeframe from them. A
`4h` candle opens at the first minute, closes at the last, and takes the highest
and lowest price in between.

The strategy sees a list of candles in time order:

- The **last** candle is still forming.
- The one **before it** is the latest finished candle.

A rule such as "on a closed candle" uses the finished one. The entry then uses the
price at that moment.

## Entries

- `signal_time` is the time of the candle that produced the signal.
- `time` is the time of the simulated entry.
- The exit checks start one minute after the entry, so the test never uses a price
  from before the entry.
- After an entry, the test waits before it accepts the next one. Without your own
  `min_gap_candles`, the wait is one hour or one candle, whichever is longer.

The strategy decides the direction:

| Direction of the strategy | On Spot | On Futures |
|---------------------------|---------|------------|
| Long only | Long entries | Long entries |
| Short only | Not possible. The API answers `400 spot_short_only`. | Short entries |
| Both | Long entries only. The estimate warns with `spot_long_entries_only`. | Both |

## Exits

A position closes at the first of these events:

1. The price reaches the stop loss.
2. The price reaches the take profit.
3. The longest holding time ends: 30 days, or the time you set in
   `max_hold_minutes`. The position closes at the next available minute.
4. On Futures, the price reaches the liquidation level.

If the take profit and the stop loss are both reached within the same minute, the
stop loss counts. If the liquidation level is reached too, liquidation counts.

### When does a take profit count as reached?

A candle has a body (open to close) and a wick (the extremes). One result contains
three views. You choose the view after the test. It costs nothing.

| View (`tp_mode`) | The take profit of a long position counts when |
|------------------|------------------------------------------------|
| `body` (default) | the higher of open and close reaches it |
| `midpoint` | the middle between that value and the high reaches it |
| `wick` | the high reaches it |

For a short position the same rules apply downward. `body` is the most careful
view, and the Marketplace uses it. The stop loss always uses the wick.

### At which price does a stop loss fill?

| Model (`stop_fill_model`) | Fill price of the stop loss |
|---------------------------|-----------------------------|
| `slippage_included` (default) | The worst price of that minute: for a long, the lowest of stop, open, and low |
| `targeted_stop` | Exactly the stop price |

This choice changes only exits by stop loss. A take profit fills at its target.

:::{dropdown} The exact rules
| Rule | Long | Short |
|------|------|-------|
| `body` | `max(open, close) >= TP` | `min(open, close) <= TP` |
| `midpoint` | `(max(open, close) + high) / 2 >= TP` | `(min(open, close) + low) / 2 <= TP` |
| `wick` | `high >= TP` | `low <= TP` |
| Fill of a stop loss with slippage | `min(open, low, SL)` | `max(open, high, SL)` |

All prices are those of the one-minute candle in which the exit happens.
:::

## Costs

The test subtracts a commission for each round trip, which is one entry and one
exit.

| Market | `commission_model` | Commission |
|--------|--------------------|------------|
| Crypto Spot | `binance_spot` | 0.2%, fixed |
| Crypto Futures | `binance_futures` | 0.07%, fixed |
| Other markets | `other` | Your own value from 0% to 0.3% |

A result with `other` cannot be published in the Marketplace.

The take profit must pay for the costs. The test raises a take profit that is too
close to the entry, or skips the signal if that is not possible.

## Balance and slots

**One instrument.** Each trade uses the whole simulated balance, unless you set
`position_pct`.

**Portfolio.** All instruments share one balance. The balance is divided into
slots (`divide`). Each position uses the balance divided by the number of slots. A
signal that finds no free slot is skipped and counted.

**Full history with several instruments.** Each instrument has its own balance and
its own result.

## Gaps in the data

The test does not invent missing minutes.

- By default, the strategy is not asked while its candles have a gap.
- If minutes are missing between an entry and its exit, the test cannot know which
  level was reached first. It marks the position with the close type `DATA_GAP`.
  The position counts as neither a gain nor a loss, and it keeps its slot. In the
  list of signals it has the skip reason `data_gap`.
- `summary.data_gap_count` in the result shows how many positions this concerns.

## Older results

These rules apply to new tests. A result saved earlier keeps the rules of the
version that created it.
