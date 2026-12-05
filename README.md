# Portfolio Insight Assistant

## The Plan

### User and purpose

Babson Investment Club members will use this portfolio-learning tool to explore club holdings, recent trades, asset choices, and possible portfolio changes. The public trial user may be a prospective investor outside the club who has no account or portfolio history. The product lets that person build a temporary sample portfolio, compare it with anonymized club examples, and receive educational analysis without seeing member names, email addresses, or individual private transaction details.

### Choices and what the user sees

A club member chooses a portfolio and asset, while a public user types or selects asset names and quantities for a temporary portfolio. Both see current prices, sector and asset information, calculated holdings, Buy/Hold/Sell or Insufficient Evidence labels, and a dropdown showing strengths, risks, supporting data, and limitations. Club members also see a **History** tab for trade and simulated-price information.

### Real data and its source

The database's `portfolios`, `trades`, `assets`, `asset_tickers`, `members`, and `closing_prices` rows are synthetic course data; they are not records of real Babson Investment Club activity or actual 2022 market history. The synthetic files and database rows come from `db/make_data.py`, and the 2022 closing prices are generated values in `db/data/closing_prices.csv`. Live current market prices and 1-month/1-year gain calculations come from Yahoo Finance through the `yfinance` Python package: <https://github.com/ranaroussi/yfinance>. The app requests recent live history and uses the latest closing price; data requested on 2026-12-05. Yahoo Finance may delay, rate-limit, or omit values; unavailable values are displayed with a warning rather than invented. No stock quote API key is required.

### Tables and joins

The main answer will join `portfolios`, `trades`, and `assets`. `portfolios.portfolio_id` connects to `trades.portfolio_id`, and `trades.asset_id` connects to `assets.asset_id`. This lets the app calculate holdings as buys minus sells, summarize each portfolio, and show the asset type and sector that affect future portfolio choices.

The optional **History** view will join `trades` to `assets` and `closing_prices`. `trades.asset_id` and `closing_prices.asset_id` identify the asset, and `trade_date` will be matched to the corresponding `price_date` to compare a trade price with the simulated closing price. Before and after each join, the app will count rows and tell the user when any rows are missing or excluded.

### AI step

The AI supports three advice sources: no portfolio, a temporary portfolio, or the selected member portfolio. It receives only grounded values such as live prices, 1-month and 1-year gain calculations, quantities, calculated allocations, database holdings, sector, and known limitations. It provides a holistic assessment plus strengths and risks for each current asset and a short list of assets with observed gains. For member portfolios, the app connects the selected trades to current ticker records. The AI cannot execute a transaction and must state uncertainty instead of inventing a price or fact. Temporary portfolios remain only in the page session.

Expanded AI advice modes are available. The default is **Concise**, with a short response highlighting key issues. **Detailed** adds more explanation and data links. **Verbose** includes all information, such as trade history and sector performance.

The AI response can be **Simple and short**, **Balanced**, or a **Detailed beginner guide**. Users may also select a time horizon and risk comfort level so the explanation matches their situation. Responses explain finance terms in plain language, show confidence and missing evidence, limit suggestions to three assets not already held, and exclude candidates without positive available gain data.

### Privacy and scope

Public users see anonymized portfolio summaries, not student identities or private member details. The product is educational and does not provide personalized financial advice or execute trades.

## How to use it

1. Open this folder in a terminal.
2. `uv sync`
3. `uv run marimo run <your-notebook>.py`, with the path to your notebook in place of `<your-notebook>.py`, angle brackets included.
