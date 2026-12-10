# Portfolio Insight Assistant

## The Plan

### User and purpose

Babson Investment Club members and public learners can use this portfolio-learning tool to explore portfolio composition, asset price history, and educational analysis. Public users can build a temporary sample portfolio and compare its ticker mix with the closest synthetic portfolio example. The comparison is based on shared tickers only; it does not rank returns or risk.

### Choices and what the user sees

A user can choose a portfolio and asset, or build a temporary portfolio by selecting or typing tickers and entering quantities. The builder shows estimated market value using current quotes, compares the selected tickers with synthetic portfolio examples, and identifies other example assets as research references, not recommendations. Asset Analysis shows a Yahoo Finance trend for a selectable 1-month, 6-month, or 1-year period; clicking a point displays its date and closing price. Users can request a separate educational AI assessment based on the selected asset's visible price range and available asset metadata. AI portfolio advice supports Concise, Detailed, and Verbose response modes, as well as Simple and short, Balanced, and Detailed beginner guide explanations. History displays the generated 2022 trade and closing-price records.

### Real data and its source

The database's `portfolios`, `trades`, `assets`, `asset_tickers`, `members`, and `closing_prices` rows are synthetic course data; they are not records of real Babson Investment Club activity or actual 2022 market history. The synthetic files and database rows come from `db/make_data.py`, and the 2022 closing prices are generated values in `db/data/closing_prices.csv`. Live current market prices and the interactive price trend come from Yahoo Finance through the `yfinance` Python package: <https://github.com/ranaroussi/yfinance>. The app requests recent live history and uses the latest closing price; the latest availability check was performed on 2026-12-09. Yahoo Finance may delay, rate-limit, or omit values; unavailable values are displayed with a warning rather than invented. No stock quote API key is required.

### Tables and joins

The main answer will join `portfolios`, `trades`, and `assets`. `portfolios.portfolio_id` connects to `trades.portfolio_id`, and `trades.asset_id` connects to `assets.asset_id`. This lets the app calculate holdings as buys minus sells, summarize each portfolio, and show the asset type and sector that affect future portfolio choices.

The temporary portfolio comparison joins trades to portfolios, assets, and current ticker records, then compares distinct ticker sets. The closest synthetic example is selected by the share of unique tickers found in both portfolios out of all unique tickers across the pair. It is a composition comparison only; the app does not infer performance or risk similarity.

The optional **History** view will join `trades` to `assets` and `closing_prices`. `trades.asset_id` and `closing_prices.asset_id` identify the asset, and `trade_date` will be matched to the corresponding `price_date` to compare a trade price with the simulated closing price. Before and after each join, the app will count rows and tell the user when any rows are missing or excluded.

### AI step

The AI supports three advice sources: no portfolio, a temporary portfolio, or the selected member portfolio. It receives grounded values such as live prices, 1-month and 1-year gain calculations, quantities, calculated allocations, database holdings, sector, and known limitations. When reviewing a temporary portfolio, it also receives the ticker-overlap comparison with the closest synthetic example. For a selected asset, a separate user-triggered assessment receives the visible price-range facts and available name, type, and sector metadata. The AI cannot execute a transaction and must state uncertainty instead of inventing a price or fact. Temporary portfolios remain only in the page session.

AI response depth can be **Concise**, **Detailed**, or **Verbose**. Generated portfolio responses are separated into expandable sections for overall assessment, portfolio observations, current assets, assets worth considering, and unknowns. The AI modes control response depth; they do not change the supplied portfolio data.

The AI response can be **Simple and short**, **Balanced**, or a **Detailed beginner guide**. Users may also select a time horizon and risk comfort level so the explanation matches their situation. Responses explain finance terms in plain language, show confidence and missing evidence, limit suggestions to three assets not already held, and exclude candidates without positive available gain data.

### Privacy and scope

All member, portfolio, trade, and historical-price records in this public course demo are generated synthetic data. They are intentionally visible to public users and do not describe actual students or investment-club activity. Do not load real member data into this deployment without first adding authentication and access controls. The product is educational and does not provide personalized financial advice or execute trades.

## 1. How to use it

[Open the Portfolio Insight Assistant](https://oim6301-final-project.onrender.com/).

The Portfolio Insight Assistant is a public educational tool for three intended users: Babson Investment Club members reviewing a selected portfolio, public users creating and analyzing a temporary portfolio, and people seeking general AI-guided learning without a portfolio. Users can review synthetic holdings and 2022 trade history, explore current Yahoo Finance price trends, compare a temporary portfolio with synthetic examples, and request educational AI insights. The app analyzes supplied and historical information; it does not forecast guaranteed future performance or provide personal financial advice.

Walkthrough video: **[Add the submitted walkthrough video link before submission.]**

If the public app is unavailable, run it locally from the repository root:

1. `uv sync`
2. `uv run python db/build.py`
3. Set `OPENROUTER_API_KEY` in the ignored local `.env` file if you want to test AI features.
4. `uv run marimo run portfolio_app.py --host 127.0.0.1 --port 2718`

For Render, `render.yaml` installs the locked dependencies, rebuilds the ignored database from tracked CSV files, and starts the app using Render's `$PORT`. Set `OPENROUTER_API_KEY` in the Render service's Environment settings; never put the key in this README or another committed file.

## 2. The person who tried it

An anonymous public user created a temporary portfolio and requested AI insights. They found the response helpful and observed that adding more assets gave the AI more information and a more holistic view of the portfolio. They also noted that a portfolio with fewer assets may depend more heavily on individual holdings, which can affect the AI's assessment.

## 3. How I know these numbers are right

The Portfolio section shows **32 trade rows after the portfolio, trade, and asset join** for the default Portfolio 1. In the runnable verification cell in [db/build.py](db/build.py#L297), SQL counts the joined rows and a Python loop independently checks the same portfolio and asset keys from `portfolios.csv`, `trades.csv`, and `assets.csv`.

The cell output was:

```text
SQL join count: 32 rows.
Python CSV loop count: 32 rows.
PASS: SQL and Python counts agree.
```

## 4. Your SQL join and your AI step

### SQL join

The Portfolio holdings query is in [portfolio_app.py](portfolio_app.py#L313). It connects each trade to its portfolio and asset, then groups transactions by asset and calculates net shares by subtracting sells from buys:

```sql
SELECT
	a.asset_name,
	a.asset_type,
	coalesce(a.sector, 'N/A') AS sector,
	sum(
		CASE
			WHEN t.trade_side = 'BUY' THEN t.quantity
			WHEN t.trade_side = 'SELL' THEN -t.quantity
			ELSE 0
		END
	) AS net_shares,
		sum(t.quantity * t.price_per_unit) AS total_trade_value,
		sum(t.fee) AS total_fees,
		count(*) AS trade_count
FROM portfolios AS p
JOIN trades AS t ON t.portfolio_id = p.portfolio_id
JOIN assets AS a ON a.asset_id = t.asset_id
WHERE p.portfolio_id = ?
GROUP BY a.asset_name, a.asset_type, a.sector
ORDER BY net_shares DESC, a.asset_name
```

In my own words: I connect each trade to the portfolio it belongs to and the asset it refers to. I group those trades by asset, add buys, subtract sells, and show the result with the asset type and sector. The `?` keeps the selected portfolio value separate from the SQL text.

### AI step

The [AI advice form](portfolio_app.py#L1379) collects the user's choices. The [portfolio prompt](portfolio_app.py#L1632) assembles grounded context, and the [OpenRouter request](portfolio_app.py#L1688) sends it for analysis. The selected-asset [assessment prompt](portfolio_app.py#L865) and [provider request](portfolio_app.py#L883) are separate and run only when requested.

In my own words: after a user asks for an assessment, the app gathers the selected portfolio or asset data, the user's explanation preferences, and the known data limitations. It reads `OPENROUTER_API_KEY` from the environment and sends that information with instructions to use plain language, avoid unsupported claims, and not give trade orders. The app displays the returned response in expandable sections; if the key, provider, or response is unavailable, it shows a warning instead. The AI does not execute trades.

## 5. The verification question

On 2026-12-10, I submitted a live portfolio review from Portfolio 1 using the app's **member portfolio** AI source, a balanced-risk goal, a 1-to-5-year horizon, and the Simple and short explanation style. The app sent the 32 trade rows and current Yahoo Finance values to OpenRouter, then returned this concise response:

> **Overall assessment:** INSUFFICIENT EVIDENCE, confidence Low. The supplied data shows mixed recent returns and no candidate assets, and past gains do not guarantee future gains, so no additions or sales can be recommended.
>
> **What this means for you:** The portfolio has broad-market ETFs, crypto, and single stocks, but position weights were not supplied, so its balance is difficult to judge. Crypto and some technology holdings showed large one-month losses. Candidate assets, costs, volatility, and correlations were not supplied.
>
> **Assets worth considering:** No candidate data was supplied, so no asset recommendation could be made.

I changed nothing because the 2026-12-10 live response was correct on the first test. I checked the member-portfolio join and holding values before the request: it returned 32 trade rows before joining and 12 grouped holding rows after the asset and ticker joins. The response correctly described the data and did not turn historical gains into a guaranteed result or trade order.

I did not accept every AI response presentation as-is. When the first AI component was added in [commit fb8751e](https://github.com/patriciabandrup/oim6301-final-project/commit/fb8751e), the model's Markdown arrived as one flat block. I asked for a fixed section structure, but I also changed the display cell: the [later commit ed8bd3c](https://github.com/patriciabandrup/oim6301-final-project/commit/ed8bd3c) parses lines beginning with `## `, stores each section under its heading, and renders the sections as expandable accordions. I knew the adjustment was needed because raw Markdown could mix the assessment, current holdings, candidates, and unknown evidence into a difficult-to-scan page. I verified the changed cell by confirming that complete `## ` headings became separate accordion entries and that an answer without recognizable headings still displayed normally through the fallback Markdown view.

I also independently checked the Yahoo Finance values supplied to the model. Examples that matched the response were META at a 3.3% one-month gain, JNJ at a 25.1% one-year gain, XOM at a 38.3% one-year gain, and AAPL at net shares of -1. The response also correctly identified ETH as down 29.5% over one month and 53.9% over one year, and BTC as down 36.6% over one month and 48.6% over one year. SPY and VTI were both shown in the broad-market ETF category, with 1-year gains of 3.2% and 3.4%, respectively. The live values were not used as forecasts.

The [AI prompt and no-unsupported-claims instructions](portfolio_app.py#L1632), [OpenRouter request](portfolio_app.py#L1688), and [member/asset join verification](db/build.py#L297) show the code used for the test. The current [AI response parsing and expandable-section cell](portfolio_app.py#L1702) shows the structure adjustment.

## 6. Going further

Beyond the initial portfolio and history workflow, I added:

- An interactive Yahoo Finance price chart with 1-month, 6-month, and 1-year ranges; clicking a point shows its date and closing price.
- A temporary-portfolio comparison that ranks synthetic examples by ticker overlap and presents additional example assets as research topics, not recommendations.
- A user-triggered AI assessment of the selected asset using the visible price range and available name, type, and sector data.
- Concise and Detailed response modes, with expandable sections for portfolio AI insights.
- A Render Blueprint that rebuilds the ignored database from tracked CSV files, plus direct dependency tracking for Altair.

The ticker-overlap comparison measures composition only, not similar returns or risk. Live quote data may be delayed or unavailable, and a live OpenRouter response should be tested and documented as part of the Section 5 verification.
