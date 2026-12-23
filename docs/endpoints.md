---
description: How to read the reference, and which page covers which task.
---

# API reference

Each page covers one task. Each operation starts with a card like this one:

| Line | What it tells you |
|------|-------------------|
| Method and path | What to send, after `https://api.beyinfinance.com` |
| Access | Whether you need a key. See [Access and API keys](authentication.md). |
| Permission | What the key must be allowed to do |
| Cost | Whether the operation spends credits |
| Effect | Whether it only reads, changes something, or places a real order |

Below the card you find the fields, an example for the terminal, Python, and
JavaScript, the answer, and the errors. The examples read your key from the
environment variables `BF_API_KEY` and `BF_API_SECRET`.

## Your account

| Page | Use it to |
|------|-----------|
| [Account](reference/account.md) | Read your plan, credits, and history |
| [API keys](reference/api-keys.md) | Check or replace your key |
| [Notifications](reference/notifications.md) | Read messages about your account |
| [Referrals](reference/referrals.md) | See invited people and use your commission |

## Strategies and signals

| Page | Use it to |
|------|-----------|
| [Strategies](reference/strategies.md) | Create, read, edit, or delete a strategy |
| [Run a backtest](reference/backtests.md) | Test a strategy on past prices |
| [Read a backtest result](reference/backtest-results.md) | Read figures and trades, and try other settings |
| [Signals](reference/signals.md) | Read open and closed signals |
| [Balance and orders](reference/orders.md) | Read your Binance balance, and place a take profit and a stop loss |

## Marketplace

| Page | Use it to |
|------|-----------|
| [Marketplace: follow strategies](reference/marketplace.md) | Browse listings and subscribe |
| [Marketplace: publish](reference/marketplace-publishing.md) | Offer your own strategy |

## Market information

| Page | Use it to |
|------|-----------|
| [Market data](reference/market-data.md) | Read prices, candles, and trading rules |
| [Trends and sentiment](reference/trends-and-sentiment.md) | Read trend breaks and the market mood |
| [News and calendar](reference/news.md) | Read rated news and economic events |
| [AI and market ratings](reference/ai.md) | Ask a question about a market |

## Community and platform

| Page | Use it to |
|------|-----------|
| [Community: chat and posts](reference/community.md) | Read and write chat messages, posts, and comments |
| [Community: leaders](reference/community-leaders.md) | Follow leaders, or apply to become one |
| [Platform](reference/platform.md) | Read public settings and the release history |

[All operations](operations.rst) lists every operation on one page. The
[Education API](education.md) covers courses.
