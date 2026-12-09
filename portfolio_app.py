import marimo

__generated_with = "0.25.1"
app = marimo.App(width="full")


@app.cell
def _():
    import os

    import duckdb
    import marimo as mo
    import requests
    import yfinance as yf
    from dotenv import load_dotenv

    live_quote_cache = {}

    load_dotenv(mo.notebook_dir() / ".env")
    return duckdb, live_quote_cache, mo, os, requests, yf


@app.cell
def _(mo):
    mo.Html(r"""
    <style>
      :root {
        --pia-navy: #102a43;
        --pia-blue: #2563eb;
        --pia-mint: #dff5ee;
        --pia-ink: #243b53;
        --pia-muted: #627d98;
        --pia-border: #d9e2ec;
        --pia-bg: #f4f7fb;
      }
      body, .marimo { background: var(--pia-bg) !important; color: var(--pia-ink); }
      .marimo .content-area { max-width: 1180px; margin: 0 auto; }
      h1, h2, h3 { color: var(--pia-navy) !important; letter-spacing: -0.02em; }
      h2 { margin-top: 1.1rem !important; padding-bottom: 0.45rem; border-bottom: 1px solid var(--pia-border); }
      table {
        width: 100%;
        border-collapse: separate !important;
        border-spacing: 0;
        border: 1px solid var(--pia-border);
        border-radius: 12px;
        overflow: hidden;
        background: white;
      }
      th { background: #eef4fb !important; color: var(--pia-navy) !important; font-weight: 700 !important; }
      th, td { padding: 10px 12px !important; }
      tr:nth-child(even) td { background: #fafcff; }
      button { border-radius: 8px !important; font-weight: 700 !important; }
      input, select, textarea { border-radius: 8px !important; }
      .pia-hero {
        background: linear-gradient(135deg, #102a43 0%, #1f4e79 62%, #2f80ed 100%);
        color: white;
        border-radius: 18px;
        padding: 28px 32px;
        margin-bottom: 18px;
        box-shadow: 0 12px 28px rgba(16, 42, 67, 0.14);
      }
      .pia-hero h1 {
        color: white !important;
        margin: 4px 0 10px 0;
        font-size: 2.15rem;
      }
      .pia-hero p {
        color: #e9f2fb;
        margin: 0 0 12px 0;
        display: none;
      }
      .pia-hero h1::after {
        content: "A clear, educational view of synthetic club holdings, temporary portfolios, and grounded analysis.";
        display: block;
        margin-top: 10px;
        color: #e9f2fb;
        font-size: 1rem;
        line-height: 1.5;
        letter-spacing: 0;
        font-weight: 500;
      }
      .pia-eyebrow {
        color: #bfe7ff;
        font-size: 0.78rem;
        font-weight: 800;
        letter-spacing: 0.12em;
        text-transform: uppercase;
      }
      .pia-club-link {
        color: white !important;
        font-weight: 700;
        text-decoration: underline;
        text-underline-offset: 3px;
      }
      .pia-section {
        background: white;
        border: 1px solid var(--pia-border);
        border-radius: 14px;
        padding: 18px 20px;
        margin: 12px 0;
        box-shadow: 0 4px 14px rgba(16, 42, 67, 0.05);
      }
    </style>
    """)
    mo.md(r"""
    <div class="pia-hero">
      <div class="pia-eyebrow">Babson Investment Club</div>
      <h1>Portfolio Insight Assistant</h1>
      <p>A clear, educational view of synthetic club holdings, temporary portfolios, and grounded analysis.</p>
      <a class="pia-club-link" href="https://www.babson.edu/undergraduate/student-life/activities/clubs-and-organizations/" target="_blank" rel="noopener noreferrer">Visit the Babson Student Clubs directory</a>
    </div>

    <div class="pia-section">

    ## Start here

    Choose a member and portfolio to review holdings and trade history, or scroll to the temporary portfolio and AI review tools.

    </div>
    """)
    return


@app.cell
def _(duckdb, mo):
    database = mo.notebook_dir() / "db" / "database.duckdb"

    with duckdb.connect(str(database), read_only=True) as _connection:
        member_rows = _connection.execute(
            """
            SELECT member_id, first_name, last_name
            FROM members
            ORDER BY member_id
            """
        ).fetchall()

    member_options = {
        f"Member {member_id}": member_id
        for member_id, _first_name, _last_name in member_rows
    }

    member_picker = mo.ui.dropdown(
        options=member_options,
        value="Member 1",
        label="Choose a member",
    )

    return database, member_picker


@app.cell
def _(database, duckdb, member_picker, mo):
    selected_member = member_picker.value

    with duckdb.connect(str(database), read_only=True) as _connection:
        portfolio_rows = _connection.execute(
            """
            SELECT portfolio_id, portfolio_name, strategy_label
            FROM portfolios
            WHERE member_id = ?
            ORDER BY portfolio_id
            """,
            [selected_member],
        ).fetchall()

    if len(portfolio_rows) == 0:
        portfolio_picker = mo.md("This member has no portfolios.")
        has_portfolio = False
    else:
        portfolio_options = {
            f"Portfolio {position}": portfolio_id
            for position, (portfolio_id, _portfolio_name, _strategy_label) in enumerate(portfolio_rows, start=1)
        }
        portfolio_picker = mo.ui.dropdown(
            options=portfolio_options,
            value="Portfolio 1",
            label="Choose a portfolio",
        )
        has_portfolio = True

    mo.vstack([member_picker, portfolio_picker])
    return database, member_picker, has_portfolio


@app.cell
def _(database, duckdb, has_portfolio, portfolio_picker, selected_member):
    if has_portfolio:
        selected_portfolio = portfolio_picker.value
        with duckdb.connect(str(database), read_only=True) as _connection:
            member_portfolios = _connection.execute(
                """
                SELECT portfolio_id
                FROM portfolios
                WHERE member_id = ?
                ORDER BY portfolio_id
                """,
                [selected_member],
            ).fetchall()

        selected_portfolio_number = 1
        for position, (_portfolio_id,) in enumerate(member_portfolios, start=1):
            if _portfolio_id == selected_portfolio:
                selected_portfolio_number = position
                break
    else:
        selected_portfolio = -1
        selected_portfolio_number = None
    return selected_portfolio, selected_portfolio_number


@app.cell
def _(
    database,
    duckdb,
    mo,
    selected_member,
    selected_portfolio,
    selected_portfolio_number,
):
    with duckdb.connect(str(database), read_only=True) as _connection:
        portfolio_count = _connection.execute(
            "SELECT count(*) FROM portfolios"
        ).fetchone()[0]

        trade_count = _connection.execute(
            "SELECT count(*) FROM trades"
        ).fetchone()[0]

        asset_count = _connection.execute(
            "SELECT count(*) FROM assets"
        ).fetchone()[0]

        joined_count = _connection.execute(
            """
            SELECT count(*)
            FROM portfolios AS p
            JOIN trades AS t ON t.portfolio_id = p.portfolio_id
            JOIN assets AS a ON a.asset_id = t.asset_id
            WHERE p.portfolio_id = ?
            """,
            [selected_portfolio],
        ).fetchone()[0]

        selected_portfolio_row = _connection.execute(
            """
            SELECT
                m.member_id,
                m.first_name,
                m.last_name,
                p.portfolio_name,
                p.strategy_label
            FROM members AS m
            JOIN portfolios AS p ON p.member_id = m.member_id
            WHERE p.portfolio_id = ?
            """,
            [selected_portfolio],
        ).fetchone()

        if selected_portfolio_row is None:
            member_row = _connection.execute(
                "SELECT member_id, first_name, last_name FROM members WHERE member_id = ?",
                [selected_member],
            ).fetchone()
            selected_portfolio_row = (
                member_row[0],
                member_row[1],
                member_row[2],
                "No portfolio",
                "N/A",
            )

        holdings_rows = _connection.execute(
            """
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
            """,
            [selected_portfolio],
        ).fetchall()

        recent_trade_rows = _connection.execute(
            """
            SELECT
                t.trade_date,
                a.asset_name,
                t.trade_side,
                t.quantity,
                t.price_per_unit,
                t.quantity * t.price_per_unit AS trade_value,
                t.fee
            FROM trades AS t
            JOIN portfolios AS p ON p.portfolio_id = t.portfolio_id
            JOIN assets AS a ON a.asset_id = t.asset_id
            WHERE p.portfolio_id = ?
            ORDER BY t.trade_date DESC, t.trade_id DESC
            LIMIT 20
            """,
            [selected_portfolio],
        ).fetchall()

        history_rows = _connection.execute(
            """
            SELECT
                t.trade_date,
                a.asset_name,
                t.trade_side,
                t.quantity,
                t.price_per_unit,
                cp.close_price,
                t.price_per_unit - cp.close_price AS price_difference,
                t.fee
            FROM trades AS t
            JOIN assets AS a ON a.asset_id = t.asset_id
            JOIN closing_prices AS cp
                ON cp.asset_id = t.asset_id
                AND cp.price_date = t.trade_date
            WHERE t.portfolio_id = ?
            ORDER BY t.trade_date DESC, t.trade_id DESC
            LIMIT 20
            """,
            [selected_portfolio],
        ).fetchall()

        history_source_count = _connection.execute(
            """
            SELECT count(*)
            FROM trades
            WHERE portfolio_id = ?
            """,
            [selected_portfolio],
        ).fetchone()[0]

        history_join_count = _connection.execute(
            """
            SELECT count(*)
            FROM trades AS t
            JOIN closing_prices AS cp
                ON cp.asset_id = t.asset_id
                AND cp.price_date = t.trade_date
            WHERE t.portfolio_id = ?
            """,
            [selected_portfolio],
        ).fetchone()[0]

        overselling_rows = _connection.execute(
            """
            WITH ordered_trades AS (
                SELECT
                    p.portfolio_id,
                    a.asset_id,
                    a.asset_name,
                    t.trade_id,
                    t.trade_date,
                    t.trade_side,
                    t.quantity,
                    sum(
                        CASE
                            WHEN t.trade_side = 'BUY' THEN t.quantity
                            WHEN t.trade_side = 'SELL' THEN -t.quantity
                            ELSE 0
                        END
                    ) OVER (
                        PARTITION BY p.portfolio_id, a.asset_id
                        ORDER BY t.trade_date, t.trade_id
                        ROWS UNBOUNDED PRECEDING
                    ) AS net_shares
                FROM portfolios AS p
                JOIN trades AS t ON t.portfolio_id = p.portfolio_id
                JOIN assets AS a ON a.asset_id = t.asset_id
            )
            SELECT
                trade_id,
                asset_name,
                trade_date,
                quantity,
                net_shares
            FROM ordered_trades
            WHERE portfolio_id = ? AND net_shares < 0
            ORDER BY trade_date, trade_id
            """,
            [selected_portfolio],
        ).fetchall()
    member_id = selected_portfolio_row[0]
    portfolio_name = selected_portfolio_row[3]

    mo.md(f"## Member {member_id}")
    mo.md(f"### Portfolio {selected_portfolio_number}")
    mo.md("#### Portfolio actions")
    mo.md(
        "Review the holdings and recent trades below before planning any future buy or sell action."
    )
    _missing_join_rows = history_source_count - joined_count
    _grouped_holding_count = len(holdings_rows)
    mo.md(
        f"Join check: {portfolio_count} portfolios × {trade_count} trades × "
        f"{asset_count} assets. Before join: **{history_source_count} trade rows** for this portfolio. "
        f"After joining portfolios, trades, and assets: **{joined_count} trade rows**; "
        f"{_missing_join_rows} rows were missing or excluded. "
        f"The grouped holdings join returned **{_grouped_holding_count} assets**."
    )

    if len(overselling_rows) > 0:
        warning_lines = []
        for trade_id, asset_name, trade_date, quantity, net_shares in overselling_rows:
            warning_lines.append(
                f"Trade {trade_id}: selling {quantity} shares of {asset_name} on "
                f"{trade_date} left a holding of {net_shares} shares."
            )
        mo.callout(
            mo.md("**Overselling warning**\n\n" + "\n\n".join(warning_lines)),
            kind="danger",
        )
    else:
        mo.md("No overselling violation was found for this portfolio.")
    return (
        history_join_count,
        history_rows,
        history_source_count,
        holdings_rows,
        overselling_rows,
        recent_trade_rows,
    )


@app.cell
def _(holdings_rows, mo):
    holdings_columns = [
        "Asset",
        "Type",
        "Sector",
        "Net shares",
        "Total trade value",
        "Total fees",
        "Trade count",
    ]

    holdings_table_rows = []
    for _row in holdings_rows:
        holdings_table_row = {
            "Asset": _row[0],
            "Type": _row[1],
            "Sector": _row[2],
            "Net shares": _row[3],
            "Total trade value": f"${float(_row[4]):,.2f}",
            "Total fees": f"${float(_row[5]):,.2f}",
            "Trade count": _row[6],
        }
        holdings_table_rows.append(holdings_table_row)

    if len(holdings_table_rows) == 0:
        holdings_view = mo.md("This portfolio has no trades in the database.")
    else:
        holdings_view = mo.ui.table(
            holdings_table_rows,
            label="Calculated holdings",
        )

    mo.vstack(
        [
            mo.md("### Holdings"),
            holdings_view,
        ]
    )
    return


@app.cell
def _(mo, recent_trade_rows):
    trade_columns = [
        "Trade date",
        "Asset",
        "Side",
        "Quantity",
        "Price per unit",
        "Trade value",
        "Fee",
    ]

    trade_table_rows = []
    for _row in recent_trade_rows:
        trade_table_row = {
            "Trade date": _row[0],
            "Asset": _row[1],
            "Side": _row[2],
            "Quantity": _row[3],
            "Price per unit": f"${float(_row[4]):,.2f}",
            "Trade value": f"${float(_row[5]):,.2f}",
            "Fee": f"${float(_row[6]):,.2f}",
        }
        trade_table_rows.append(trade_table_row)

    if len(trade_table_rows) == 0:
        trade_view = mo.md("This portfolio has no trade history.")
    else:
        trade_view = mo.ui.table(
            trade_table_rows,
            label="Most recent 20 trades",
        )

    mo.vstack(
        [
            mo.md("### Recent trade history"),
            trade_view,
            mo.md(
                "The database contains simulated 2022 activity, not real investment-club trades."
            ),
        ]
    )
    return


@app.cell
def _(mo, overselling_rows):
    if len(overselling_rows) > 0:
        mo.md("### Warning: Potential Overselling Detected")
        mo.md(
            "The following rows indicate potential overselling, where the trade history shows more shares sold than owned:"
        )

        overselling_columns = [
            "Trade ID",
            "Asset",
            "Trade date",
            "Quantity",
            "Net shares",
        ]

        overselling_table_rows = []
        for _row in overselling_rows:
            overselling_table_rows.append(dict(zip(overselling_columns, _row)))

        overselling_view = mo.ui.table(
            overselling_table_rows,
            label="Potential overselling rows",
        )
    else:
        overselling_view = mo.md("No overselling violations are shown for this portfolio.")

    overselling_view
    return


@app.cell
def _(history_join_count, history_rows, history_source_count, mo):
    mo.md("### Trade Price Check")
    _missing_history_rows = history_source_count - history_join_count
    mo.md(
        f"Before join: **{history_source_count} trade rows**. "
        f"After joining with closing prices: **{history_join_count} matched trade rows**. "
        f"**{_missing_history_rows} trade rows** had no matching synthetic closing price and were excluded."
    )

    history_table_rows = []
    for _row in history_rows:
        history_table_rows.append(
            {
                "Trade date": _row[0],
                "Asset": _row[1],
                "Side": _row[2],
                "Quantity": _row[3],
                "Trade price": f"${float(_row[4]):,.2f}",
                "Closing price": f"${float(_row[5]):,.2f}",
                "Difference": f"${float(_row[6]):,.2f}",
            }
        )

    if len(history_table_rows) == 0:
        history_view = mo.md("No trades matched a closing price.")
    else:
        history_view = mo.ui.table(
            history_table_rows,
            label="Most recent 20 trade-versus-close comparisons",
        )

    mo.vstack(
        [
            history_view,
            mo.md(
                "These closing prices are synthetic 2022 values, not live or real historical market data."
            ),
        ]
    )
    return


@app.cell
def _(duckdb, mo):
    live_database = mo.notebook_dir() / "db" / "database.duckdb"

    with duckdb.connect(str(live_database), read_only=True) as _connection:
        live_asset_rows = _connection.execute(
            """
            SELECT a.asset_name, ticker_table.ticker
            FROM assets AS a
            JOIN asset_tickers AS ticker_table ON ticker_table.asset_id = a.asset_id
            WHERE a.asset_type IN ('stock', 'etf')
              AND ticker_table.valid_to IS NULL
            ORDER BY a.asset_name
            """
        ).fetchall()

    live_asset_options = {
        f"{asset_name} ({ticker})": ticker
        for asset_name, ticker in live_asset_rows
    }

    live_asset_picker = mo.ui.dropdown(
        options=live_asset_options,
        value=f"{live_asset_rows[0][0]} ({live_asset_rows[0][1]})",
        label="Check a live stock or ETF price",
    )

    typed_ticker = mo.ui.text(
        value="",
        label="Or type another ticker",
        placeholder="Example: TSLA",
    )

    mo.vstack([live_asset_picker, typed_ticker])
    return live_asset_picker, typed_ticker


@app.cell
def _(live_asset_picker, live_quote_cache, mo, typed_ticker, yf):
    entered_ticker = typed_ticker.value.strip().upper()
    selected_ticker = entered_ticker if entered_ticker else live_asset_picker.value

    if selected_ticker in live_quote_cache:
        _selected_quote_price = live_quote_cache[selected_ticker]
        live_quote = mo.vstack(
            [
                mo.md(f"### Latest quote: {selected_ticker}"),
                mo.md(f"**Price:** ${_selected_quote_price:,.2f}"),
                mo.md("Source: Yahoo Finance through yfinance. Delayed or unavailable values should be treated as informational, not guaranteed."),
            ]
        )
    else:
        try:
            _ticker_history = yf.Ticker(selected_ticker).history(
                period="5d",
                interval="1d",
                auto_adjust=True,
            )

            if _ticker_history.empty:
                live_quote = mo.callout(
                    mo.md("No live quote was returned. Check that the ticker is supported."),
                    kind="warn",
                )
            else:
                _selected_quote_price = float(_ticker_history["Close"].iloc[-1])
                live_quote_cache[selected_ticker] = _selected_quote_price
                live_quote = mo.vstack(
                    [
                        mo.md(f"### Latest quote: {selected_ticker}"),
                        mo.md(f"**Price:** ${_selected_quote_price:,.2f}"),
                        mo.md("Source: Yahoo Finance through yfinance. Delayed or unavailable values should be treated as informational, not guaranteed."),
                    ]
                )
        except Exception:
            live_quote = mo.callout(
                mo.md("The live market request failed. No price was invented; try again later."),
                kind="warn",
            )

    live_quote
    return


@app.cell
def _(duckdb, mo):
    temp_database = mo.notebook_dir() / "db" / "database.duckdb"

    with duckdb.connect(str(temp_database), read_only=True) as _connection:
        temp_asset_rows = _connection.execute(
            """
            SELECT a.asset_name, ticker_table.ticker, a.asset_type
            FROM assets AS a
            JOIN asset_tickers AS ticker_table ON ticker_table.asset_id = a.asset_id
            WHERE a.asset_type IN ('stock', 'etf')
              AND ticker_table.valid_to IS NULL
            ORDER BY a.asset_name
            """
        ).fetchall()

    temp_asset_options = {
        f"{asset_name} ({ticker}) — {asset_type.title()}": ticker
        for asset_name, ticker, asset_type in temp_asset_rows
    }
    temp_asset_options["Type another ticker..."] = "__CUSTOM__"

    temp_asset_types = {
        ticker: asset_type.title()
        for _asset_name, ticker, asset_type in temp_asset_rows
    }

    get_temp_asset_count, set_temp_asset_count = mo.state(3)

    def add_asset_row(_):
        if get_temp_asset_count() < 10:
            set_temp_asset_count(lambda _count: _count + 1)

    add_asset_button = mo.ui.button(
        label="+ Add asset",
        on_click=add_asset_row,
    )

    mo.md("## Temporary portfolio builder")
    mo.md("Choose an asset and enter the quantity. Add more rows as needed.")
    mo.hstack([add_asset_button])
    return get_temp_asset_count, temp_asset_options, temp_asset_types


@app.cell
def _(get_temp_asset_count, mo, temp_asset_options):
    batch_fields = {}

    for _row_number in range(1, get_temp_asset_count() + 1):
        batch_fields[f"asset_{_row_number}"] = mo.ui.dropdown(
            options=temp_asset_options,
            value=next(iter(temp_asset_options), "Apple (AAPL)"),
            label=f"Asset {_row_number}",
        )
        batch_fields[f"custom_ticker_{_row_number}"] = mo.ui.text(
            value="",
            label=f"Ticker {_row_number}",
            placeholder="Example: TSLA",
        )
        batch_fields[f"quantity_{_row_number}"] = mo.ui.number(
            value=0,
            start=0,
            step=1,
            label=f"Quantity {_row_number}",
        )

    form_lines = []
    for _row_number in range(1, get_temp_asset_count() + 1):
        form_lines.append(
            f"**Asset {_row_number}:** {{asset_{_row_number}}}  "
            f"**Custom ticker:** {{custom_ticker_{_row_number}}}  "
            f"**Quantity {_row_number}:** {{quantity_{_row_number}}}"
        )

    portfolio_form = mo.md("\n\n".join(form_lines)).batch(**batch_fields).form(
        submit_button_label="Calculate temporary portfolio"
    )

    portfolio_form
    return (portfolio_form,)


@app.cell
def _(live_quote_cache, mo, portfolio_form, temp_asset_types, yf):
    temp_portfolio_rows = []
    temp_total_value = 0.0

    if portfolio_form.value is None:
        calculation_output = mo.md("Enter quantities and calculate the temporary portfolio.")
    else:
        unavailable_rows = 0
        unavailable_tickers = []

        for row_number in range(1, 11):
            selected_asset = portfolio_form.value.get(f"asset_{row_number}")
            custom_ticker = str(
                portfolio_form.value.get(f"custom_ticker_{row_number}", "")
            ).strip().upper()

            if selected_asset == "__CUSTOM__" and custom_ticker:
                ticker = custom_ticker
            else:
                ticker = selected_asset

            _quantity = portfolio_form.value.get(f"quantity_{row_number}")

            if not ticker or ticker == "__CUSTOM__" or _quantity is None or _quantity <= 0:
                continue

            _portfolio_price = live_quote_cache.get(ticker)

            if _portfolio_price is None:
                try:
                    _ticker_history = yf.Ticker(ticker).history(
                        period="5d",
                        interval="1d",
                        auto_adjust=True,
                    )

                    if _ticker_history.empty:
                        unavailable_rows += 1
                        if ticker not in unavailable_tickers:
                            unavailable_tickers.append(ticker)
                        continue

                    _portfolio_price = float(_ticker_history["Close"].iloc[-1])
                    live_quote_cache[ticker] = _portfolio_price
                except Exception:
                    unavailable_rows += 1
                    if ticker not in unavailable_tickers:
                        unavailable_tickers.append(ticker)
                    continue

            position_value = _quantity * _portfolio_price
            temp_total_value += position_value

            temp_portfolio_rows.append(
                {
                    "Asset": ticker,
                    "Type": temp_asset_types.get(ticker, "Other"),
                    "Quantity": _quantity,
                    "Live price": f"${_portfolio_price:,.2f}",
                    "Cost": f"${position_value:,.2f}",
                }
            )

        if len(temp_portfolio_rows) > 0:
            holdings_output = mo.ui.table(
                temp_portfolio_rows,
                label="Temporary holdings",
            )
        else:
            holdings_output = mo.md("No valid holdings were calculated.")

        calculation_output = mo.vstack(
            [
                holdings_output,
                mo.md(f"## Estimated portfolio cost: ${temp_total_value:,.2f}"),
                mo.md(
                    f"Could not get a live quote for **{unavailable_rows}** selected assets: "
                    f"{', '.join(unavailable_tickers)}."
                ),
                mo.md(
                    "This temporary portfolio exists only on the page. It is not saved and is not a trade recommendation."
                ),
            ]
        )

    calculation_output
    return temp_portfolio_rows, temp_total_value


@app.cell
def _(mo):
    ai_fields = {
        "advice_source": mo.ui.dropdown(
            options=[
                "Suggest assets — no portfolio",
                "Review my temporary portfolio",
                "Review my selected member portfolio",
            ],
            value="Suggest assets — no portfolio",
            label="What should the AI review?",
        ),
        "investment_goal": mo.ui.dropdown(
            options=["Balanced growth", "Income", "Growth", "Lower risk"],
            value="Balanced growth",
            label="Investment goal",
        ),
        "response_style": mo.ui.dropdown(
            options=["Simple and short", "Balanced", "Detailed beginner guide"],
            value="Simple and short",
            label="How much explanation?",
        ),
        "time_horizon": mo.ui.dropdown(
            options=["Less than 1 year", "1 to 5 years", "More than 5 years", "Not sure"],
            value="Not sure",
            label="Time horizon",
        ),
        "risk_comfort": mo.ui.dropdown(
            options=["Lower risk", "Balanced risk", "Higher risk", "Not sure"],
            value="Not sure",
            label="Risk comfort",
        ),
        "review_request": mo.ui.text_area(
            value="Suggest assets with recent gains and explain strengths and risks for each.",
            label="Additional request",
            rows=3,
        ),
    }

    ai_form = mo.md(
        "**Advice source:** {advice_source}\n\n"
        "**Investment goal:** {investment_goal}\n\n"
        "**How much explanation:** {response_style}\n\n"
        "**Time horizon:** {time_horizon}\n\n"
        "**Risk comfort:** {risk_comfort}\n\n"
        "**Additional request:**\n\n{review_request}"
    ).batch(**ai_fields).form(submit_button_label="Get AI portfolio advice")

    mo.md("## AI portfolio review")
    ai_form
    return (ai_form,)


@app.cell
def _(
    ai_form,
    database,
    duckdb,
    mo,
    os,
    requests,
    selected_portfolio,
    temp_asset_options,
    temp_portfolio_rows,
    temp_total_value,
    yf,
):
    if ai_form.value is None:
        ai_output = mo.md("Choose an advice source, then request AI portfolio advice.")
    else:
        openrouter_key = os.getenv("OPENROUTER_API_KEY")
        if not openrouter_key:
            ai_output = mo.callout(
                mo.md("The AI API key is missing. No analysis was generated."),
                kind="warn",
            )
        else:
            _goal = ai_form.value["investment_goal"]
            _review_request = ai_form.value["review_request"]
            _advice_source = ai_form.value["advice_source"]
            _response_style = ai_form.value["response_style"]
            _time_horizon = ai_form.value["time_horizon"]
            _risk_comfort = ai_form.value["risk_comfort"]

            def _get_asset_gains(_ticker):
                try:
                    _history = yf.Ticker(_ticker).history(
                        period="1y",
                        interval="1d",
                        auto_adjust=True,
                    )
                    if _history.empty:
                        return None

                    _latest = float(_history["Close"].iloc[-1])
                    _one_year_start = float(_history["Close"].iloc[0])
                    _one_year_gain = (
                        (_latest - _one_year_start) / _one_year_start * 100
                        if _one_year_start != 0
                        else None
                    )
                    _one_month_index = max(0, len(_history) - 21)
                    _one_month_start = float(_history["Close"].iloc[_one_month_index])
                    _one_month_gain = (
                        (_latest - _one_month_start) / _one_month_start * 100
                        if _one_month_start != 0
                        else None
                    )
                    return {
                        "ticker": _ticker,
                        "latest_price": _latest,
                        "one_month_gain": _one_month_gain,
                        "one_year_gain": _one_year_gain,
                    }
                except Exception:
                    return None

            _portfolio_summary = "No portfolio selected."
            _existing_asset_lines = []
            _existing_tickers = []

            if _advice_source == "Review my temporary portfolio":
                if len(temp_portfolio_rows) == 0:
                    _portfolio_summary = "No valid temporary holdings were selected."
                    _existing_asset_lines = []
                else:
                    _allocation_lines = []
                    for _row in temp_portfolio_rows:
                        _cost_text = str(_row["Cost"]).replace("$", "").replace(",", "")
                        try:
                            _cost_value = float(_cost_text)
                            _allocation = _cost_value / temp_total_value * 100 if temp_total_value > 0 else 0.0
                        except ValueError:
                            _allocation = 0.0

                        _allocation_lines.append(
                            f"- {_row['Asset']}: {_row['Type']}, {_row['Quantity']} shares, "
                            f"latest price {_row['Live price']}, cost {_row['Cost']} ({_allocation:.1f}% of portfolio)"
                        )
                        if _row["Asset"] not in _existing_tickers:
                            _existing_tickers.append(_row["Asset"])

                        _gain = _get_asset_gains(_row["Asset"])
                        if _gain:
                            _month = f"{_gain['one_month_gain']:.1f}%" if _gain["one_month_gain"] is not None else "N/A"
                            _year = f"{_gain['one_year_gain']:.1f}%" if _gain["one_year_gain"] is not None else "N/A"
                            _existing_asset_lines.append(
                                f"- {_row['Asset']}: 1-month gain {_month}, 1-year gain {_year}, "
                                f"latest price ${_gain['latest_price']:,.2f}"
                            )
                            _existing_tickers.append(_row["Asset"])

                    _portfolio_summary = "\n".join(_allocation_lines)

            elif _advice_source == "Review my selected member portfolio":
                with duckdb.connect(str(database), read_only=True) as _connection:
                    _before_member_join_count = _connection.execute(
                        "SELECT count(*) FROM trades WHERE portfolio_id = ?",
                        [selected_portfolio],
                    ).fetchone()[0]

                    _member_rows = _connection.execute(
                        """
                        SELECT
                            a.asset_name,
                            tk.ticker,
                            a.asset_type,
                            coalesce(a.sector, 'N/A') AS sector,
                            sum(
                                CASE
                                    WHEN t.trade_side = 'BUY' THEN t.quantity
                                    WHEN t.trade_side = 'SELL' THEN -t.quantity
                                    ELSE 0
                                END
                            ) AS net_shares
                        FROM trades AS t
                        JOIN assets AS a ON a.asset_id = t.asset_id
                        JOIN asset_tickers AS tk ON tk.asset_id = a.asset_id
                            AND tk.valid_to IS NULL
                        WHERE t.portfolio_id = ?
                        GROUP BY a.asset_name, tk.ticker, a.asset_type, a.sector
                        ORDER BY net_shares DESC, a.asset_name
                        """,
                        [selected_portfolio],
                    ).fetchall()

                    _after_member_join_count = len(_member_rows)

                _allocation_lines = []
                for _asset_name, _ticker, _asset_type, _sector, _net_shares in _member_rows:
                    _allocation_lines.append(
                        f"- {_asset_name} ({_ticker}): {_asset_type}, sector {_sector}, net shares {_net_shares}"
                    )
                    if _ticker not in _existing_tickers:
                        _existing_tickers.append(_ticker)
                    _gain = _get_asset_gains(_ticker)
                    if _gain:
                        _month = f"{_gain['one_month_gain']:.1f}%" if _gain["one_month_gain"] is not None else "N/A"
                        _year = f"{_gain['one_year_gain']:.1f}%" if _gain["one_year_gain"] is not None else "N/A"
                        _existing_asset_lines.append(
                            f"- {_asset_name} ({_ticker}): 1-month gain {_month}, 1-year gain {_year}, "
                            f"latest price ${_gain['latest_price']:,.2f}"
                        )
                        _existing_tickers.append(_ticker)

                _portfolio_summary = "\n".join(_allocation_lines) if _allocation_lines else "No holdings were found for this portfolio."

            _candidate_tickers = []
            for _ticker in temp_asset_options.values():
                if _ticker != "__CUSTOM__" and _ticker not in _candidate_tickers:
                    _candidate_tickers.append(_ticker)

            _suggested_assets = []
            for _ticker in _candidate_tickers:
                _gain = _get_asset_gains(_ticker)
                if _gain:
                    _month = _gain["one_month_gain"]
                    _year = _gain["one_year_gain"]
                    if (_month is not None and _month > 0) or (_year is not None and _year > 0):
                        _suggested_assets.append(_gain)

            _suggested_assets = [
                _asset
                for _asset in _suggested_assets
                if _asset["ticker"] not in _existing_tickers
            ]
            _suggested_assets = sorted(
                _suggested_assets,
                key=lambda _asset: max(
                    _asset["one_month_gain"] if _asset["one_month_gain"] is not None else -999,
                    _asset["one_year_gain"] if _asset["one_year_gain"] is not None else -999,
                ),
                reverse=True,
            )[:3]

            _suggestion_lines = []
            for _gain in _suggested_assets:
                _month_gain_text = (
                    f"{_gain['one_month_gain']:.1f}%"
                    if _gain["one_month_gain"] is not None
                    else "N/A"
                )
                _year_gain_text = (
                    f"{_gain['one_year_gain']:.1f}%"
                    if _gain["one_year_gain"] is not None
                    else "N/A"
                )
                _suggestion_lines.append(
                    f"- {_gain['ticker']}: latest price ${_gain['latest_price']:,.2f}, "
                    f"1-month gain {_month_gain_text}, 1-year gain {_year_gain_text}"
                )

            _suggestion_summary = "\n".join(_suggestion_lines) if _suggestion_lines else "No candidate passed the gain check."
            _existing_summary = "\n".join(_existing_asset_lines) if _existing_asset_lines else "No current holding gain data was available."

            _member_join_note = ""
            if _advice_source == "Review my selected member portfolio":
                _member_join_note = (
                    f"Member portfolio join check: {_before_member_join_count} trade rows before the asset/ticker join; "
                    f"{_after_member_join_count} grouped holding rows after the asset/ticker join."
                )

            prompt = (
                "You are an educational portfolio analysis assistant. Do not place trades or claim guaranteed returns. "
                "Do not invent asset prices, returns, company facts, or certainty.\n\n"
                "Plain-language rules:\n"
                "- Use short sentences and words a beginner can understand.\n"
                "- Explain any finance term in parentheses the first time you use it.\n"
                "- Separate what the data shows from what is unknown.\n"
                "- Do not turn a recent gain into a promise or recommendation to buy.\n"
                "- Base every statement only on the supplied data.\n"
                "- Treat latest prices and gains as historical or delayed information, not guaranteed execution prices.\n"
                "- Past gains do not guarantee future gains.\n\n"
                f"Investment goal: {_goal}\n"
                f"Time horizon: {_time_horizon}\n"
                f"Risk comfort: {_risk_comfort}\n"
                f"Explanation style: {_response_style}\n"
                f"User request: {_review_request}\n"
                f"Advice source: {_advice_source}\n"
                f"Portfolio or holding context:\n{_portfolio_summary}\n\n"
                f"Current asset gain data:\n{_existing_summary}\n\n"
                f"Top candidate assets with available gain data:\n{_suggestion_summary}\n"
                f"{_member_join_note}\n\n"
                "Use this exact Markdown structure:\n"
                "## Overall assessment\n"
                "**Label:** BUY, HOLD, SELL, or INSUFFICIENT EVIDENCE\n"
                "**Confidence:** High, Medium, or Low\n"
                "**Why:** Two short plain-language sentences\n\n"
                "## What this means for you\n"
                "Give the strongest two or three observations about goal fit, diversification, risk, and missing evidence.\n"
                "Explain diversification as holding different investments so one result does not control the whole portfolio.\n"
                "Explain concentration as having too much of the portfolio in one asset or sector.\n\n"
                "## Your current assets\n"
                "For each current or temporary asset, include:\n"
                "### Asset ticker\n"
                "**Strength:** One fact-based point in plain language\n"
                "**Risk:** One fact-based point in plain language\n\n"
                "## Assets worth considering\n"
                "For at most three candidates, include:\n"
                "### Asset ticker\n"
                "**Observed gain:** The supplied 1-month or 1-year gain only\n"
                "**Strength:** One possible diversification or goal-fit point only if supported by the supplied data\n"
                "**Risk:** One clear risk without inventing company-specific claims\n\n"
                "## What is still unknown\n"
                "One short sentence about missing evidence, quote timing, or data quality.\n\n"
                "Match the response length to the selected explanation style. "
                "Simple and short means at most 6 bullets total. "
                "Balanced means at most 10 bullets total. "
                "Detailed beginner guide may explain terms but should remain easy to read.\n\n"
                "Do not add a buy or sell order or claim that an asset is certain to rise."
            )

            try:
                ai_response = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {openrouter_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "deepseek/deepseek-v4.1-flash-1017",
                        "messages": [
                            {"role": "system", "content": "You provide educational portfolio analysis, not financial advice."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.2,
                    },
                    timeout=30,
                )
                ai_response.raise_for_status()
                ai_answer = ai_response.json()["choices"][0]["message"]["content"]

                ai_output = mo.vstack(
                    [
                        mo.md("### AI assessment"),
                        mo.md(ai_answer),
                        mo.md("Educational analysis only. It is not financial advice or a trade instruction."),
                    ]
                )
            except requests.HTTPError as _http_error:
                _status_code = _http_error.response.status_code if _http_error.response is not None else "unknown"
                ai_output = mo.callout(
                    mo.md(f"The AI provider returned HTTP {_status_code}. The review was not completed."),
                    kind="warn",
                )
            except requests.RequestException:
                ai_output = mo.callout(
                    mo.md("The AI provider could not be reached. Check your internet connection and try again."),
                    kind="warn",
                )
            except (KeyError, IndexError):
                ai_output = mo.callout(
                    mo.md("The AI provider returned an unexpected response. No recommendation was invented."),
                    kind="warn",
                )

    ai_output
    return


if __name__ == "__main__":
    app.run()
