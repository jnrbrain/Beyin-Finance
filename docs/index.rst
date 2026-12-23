:description: Read market data, test trading strategies, and follow signals from your own program.
:hide-toc:

Beyin Finance API
=================

.. container:: bf-lead

   Read market prices, test a trading strategy on past data, and follow its
   signals from your own program or AI agent.

You can read a live Bitcoin price now, without an account:

.. code-block:: bash

   curl 'https://api.beyinfinance.com/tradingdata?request_type=market_quote&symbol=BTCUSDT'

Start here
----------

.. grid:: 1 2 2 3
   :gutter: 2
   :class-container: bf-cards

   .. grid-item-card:: New to this?
      :link: concepts
      :link-type: doc

      Learn the words and see how the parts fit together.

   .. grid-item-card:: Make a first request
      :link: quickstart
      :link-type: doc

      Read a price, create a key, and check it. Five minutes.

   .. grid-item-card:: Connect an AI agent
      :link: ai-agents
      :link-type: doc

      Files your agent can read, and rules that keep it safe.

What do you want to do?
-----------------------

.. grid:: 1 2 2 3
   :gutter: 2
   :class-container: bf-cards

   .. grid-item-card:: Read prices
      :link: reference/market-data
      :link-type: doc

      Quotes and candles for crypto, forex, and commodities. No key needed.

   .. grid-item-card:: Test an idea
      :link: strategy-backtest
      :link-type: doc

      Describe a rule in your own words and run it on past prices.

   .. grid-item-card:: Follow signals
      :link: reference/signals
      :link-type: doc

      Read open and closed signals of your strategies and subscriptions.

   .. grid-item-card:: Use the Marketplace
      :link: reference/marketplace
      :link-type: doc

      Browse published strategies, subscribe, or offer your own.

   .. grid-item-card:: Protect a position
      :link: reference/orders
      :link-type: doc

      Place a take profit and a stop loss for a coin you hold on Binance.

   .. grid-item-card:: Solve a problem
      :link: troubleshooting
      :link-type: doc

      Steps for keys, limits, lost answers, and unclear orders.

Good to know
------------

* A new key can only read. You add the permissions to spend credits or to place
  orders yourself.
* Beyin Finance does not hold your money. Your funds stay on your exchange.
* A backtest reports the past. It is not investment advice and does not promise a
  result.

Look something up in :doc:`all operations <operations>`, or read how the
:doc:`reference <endpoints>` is organized.

.. toctree::
   :caption: Start
   :hidden:

   concepts
   quickstart
   authentication
   requests
   errors
   plans-and-credits
   ai-agents

.. toctree::
   :caption: Guides
   :hidden:

   strategy-backtest
   backtest-model
   troubleshooting

.. toctree::
   :caption: API reference
   :hidden:

   Overview <endpoints>
   operations
   reference/account
   reference/api-keys
   reference/strategies
   reference/backtests
   reference/backtest-results
   reference/signals
   reference/orders
   reference/marketplace
   reference/marketplace-publishing
   reference/market-data
   reference/trends-and-sentiment
   reference/news
   reference/ai
   reference/community
   reference/community-leaders
   reference/notifications
   reference/referrals
   reference/platform

.. toctree::
   :caption: Education API
   :hidden:

   Overview and catalog <education>
   education-students
   education-instructors

.. toctree::
   :caption: About
   :hidden:

   contributors
