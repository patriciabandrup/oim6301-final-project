# Portfolio Insight Assistant

## The Plan

### User and purpose

Babson Investment Club members will use this portfolio-learning tool to explore club holdings, recent trades, asset choices, and possible portfolio changes. The public trial user may be a prospective investor outside the club who has no account or portfolio history. The product lets that person build a temporary sample portfolio, compare it with anonymized club examples, and receive educational analysis without seeing member names, email addresses, or individual private transaction details.

### Choices and what the user sees

A club member chooses a portfolio and asset, while a public user types or selects asset names and quantities for a temporary portfolio. Both see current prices, sector and asset information, calculated holdings, Buy/Hold/Sell or Insufficient Evidence labels, and a dropdown showing strengths, risks, supporting data, and limitations. Club members also see a **History** tab for trade and simulated-price information.

### Real data and its source

The database's `portfolios`, `trades`, `assets`, `asset_tickers`, `members`, and `closing_prices` rows are synthetic course data; they are not records of real Babson Investment Club activity or actual 2022 market history. The synthetic files and database rows come from `db/make_data.py`, and the 2022 closing prices are generated values in `db/data/closing_prices.csv`. Live current market prices come from Alpha Vantage: <https://www.alphavantage.co/>. The app requested live quote data on 2026-12-05 using the `GLOBAL_QUOTE` endpoint. Alpha Vantage may delay, limit, or omit values; unavailable quotes are displayed with a warning rather than invented. The API key is read only from the ignored `.env` file.

### Tables and joins

The main answer will join `portfolios`, `trades`, and `assets`. `portfolios.portfolio_id` connects to `trades.portfolio_id`, and `trades.asset_id` connects to `assets.asset_id`. This lets the app calculate holdings as buys minus sells, summarize each portfolio, and show the asset type and sector that affect future portfolio choices.

The optional **History** view will join `trades` to `assets` and `closing_prices`. `trades.asset_id` and `closing_prices.asset_id` identify the asset, and `trade_date` will be matched to the corresponding `price_date` to compare a trade price with the simulated closing price. Before and after each join, the app will count rows and tell the user when any rows are missing or excluded.

### AI step

For a selected asset or temporary portfolio, the app sends the AI only grounded values: the live price and source status, selected quantities, calculated allocation, database holdings or trade totals, sector, and known data limitations. The AI gives the user a plain-language strengths-and-risks explanation and an asset label: Buy, Hold, Sell, or Insufficient Evidence. It cannot execute a transaction, and it must state uncertainty instead of inventing a price or fact. Temporary portfolios remain in the page session and are not saved to the database.

### Privacy and scope

Public users see anonymized portfolio summaries, not student identities or private member details. The product is educational and does not provide personalized financial advice or execute trades.

## How to use it

1. Open this folder in a terminal.
2. `uv sync`
3. `uv run marimo run <your-notebook>.py`, with the path to your notebook in place of `<your-notebook>.py`, angle brackets included.
