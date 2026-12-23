---
description: The words and the main flow of Beyin Finance, explained without prior knowledge.
---

# Key ideas

Read this page first if trading or APIs are new to you. The other pages use
these words without explaining them again.

## What Beyin Finance does

You describe a trading rule in plain words, for example "buy when the 9-period
average crosses above the 21-period average". Beyin Finance turns the rule into
a **strategy**, tests it on past prices, and then watches the market and sends
you a **signal** when the rule is met. You decide what to do with the signal.

Beyin Finance does not hold your money. Your funds stay in your own exchange
account. Test results describe the past and do not promise a future result.

## What the API does

An **API** lets a program do what you would otherwise do by hand in the app. Your
program sends a **request** to an address. The server sends back a **response**.
Both use **JSON**, a text format made of names and values.

## How the parts fit together

1. **Strategy.** You describe the rule. The API creates the strategy.
2. **Backtest.** The API tests the strategy on past prices and reports the result.
3. **Listing.** If the result qualifies, you can publish it in the Marketplace.
   This step is optional.
4. **Subscription.** Another person subscribes to the listing. If it has a price,
   they pay in credits.
5. **Signal.** When the rule is met on live prices, the API creates a signal.
6. **Order.** The person reviews the signal and can place an order on Binance.

[From idea to live signal](strategy-backtest.md) shows the request for each step.

## Words from the API

:::{glossary}
API key
  A pair of values, a key and a secret, that tells the server which account a
  request belongs to. See [Access and API keys](authentication.md).

Permission
  What a key may do: `read`, `write`, `credits`, or `trade`.

App session
  The state of being signed in to the Beyin Finance app or website. A few
  operations accept only this and refuse API keys.

Operation
  One thing the API can do, such as "get account info". Each operation has a
  method (`GET` or `POST`) and a path.

Cursor
  A marker that points to the next page of a long list. You send it back
  unchanged to get that page.

Idempotency key
  A value you invent for one action. If the connection drops and you send the
  request again with the same value, the server does the action once.
:::

## Words from trading

:::{glossary}
Symbol
  The name of a market, such as `BTCUSDT`: Bitcoin priced in USDT. Some fields
  use only the coin, such as `BTC`.

Candle
  The price movement of one period: the open, high, low, and close price, and
  the volume.

Timeframe
  The length of one candle, such as `15m`, `1h`, or `4h`.

Spot
  Buying and selling the coin itself. Beyin Finance places live orders only on
  Spot.

Futures
  Trading a contract on the price. It allows leverage and short positions.
  Beyin Finance offers Futures in backtests and signals, not in live orders.

Long
  A position that gains when the price rises.

Short
  A position that gains when the price falls.

Leverage
  A multiplier on the position size. It multiplies both gains and losses.

Take profit
  The price at which a position closes with a gain. Short form: TP.

Stop loss
  The price at which a position closes to limit a loss. Short form: SL.

OCO
  "One cancels the other". A take-profit order and a stop-loss order placed
  together. When one is filled, the exchange cancels the other.

Commission
  The fee the exchange takes for a trade.

Slippage
  The difference between the price you asked for and the price you got.

Drawdown
  The fall from a peak in the balance to the next low, in percent. The largest
  one is the maximum drawdown.

Win rate
  The share of closed trades that ended with a gain.
:::

## Words from Beyin Finance

:::{glossary}
Beyin ID
  The six-character code of an account, such as `AB2JK3`.

Strategy
  A trading rule stored in your account: when to enter, and usually when to exit.

Backtest
  A test of a strategy on past prices.

Signal
  A message that the rule of a strategy was met on live prices. A signal is not
  an order.

Listing
  A strategy published in the Marketplace for others to subscribe to.

Slot
  One place for an open position. With three slots, a portfolio holds at most
  three positions at a time. The API field is `divide`.

Credits
  The unit you pay with inside Beyin Finance. See
  [Plans and credits](plans-and-credits.md).

Leader
  An account approved to publish community posts and courses.
:::

## The app, the website, and the Telegram bot

The app, the website, and the Telegram bot use the same account and the same
strategies as the API. The Telegram bot shows account information, delivers
signals, starts strategies and backtests, and guides Spot orders that you
confirm yourself. Its buttons for registration, sign-in, and account linking
open the official Beyin Finance Mini App.

The bot never asks for a password, a Binance key, or a Developer API key in
chat. It can send a short-lived account recovery code in a private chat, which
you use on the official recovery page. Integrations use the operations in this
reference, not the bot.
