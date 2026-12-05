import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import os

    import duckdb
    import marimo as mo
    import requests
    from dotenv import load_dotenv

    load_dotenv(mo.notebook_dir() / ".env")

    return duckdb, mo, os, requests


@app.cell
def _(mo):
    mo.md(r"""
    # Portfolio Insight Assistant

    This first view explores the existing synthetic portfolio database.
    It does not use live prices or personalized member information.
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

    member_picker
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
    return has_portfolio, portfolio_picker, selected_member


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
    mo.md(
        f"Join check: {portfolio_count} portfolios × {trade_count} trades × "
        f"{asset_count} assets; this portfolio join returns **{joined_count} trade rows**."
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
    mo.md(
        f"Before join: **{history_source_count} trade rows**. "
        f"After joining with closing prices: **{history_join_count} matched trade rows**."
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
def _(live_asset_picker, typed_ticker, mo, os, requests):
    entered_ticker = typed_ticker.value.strip().upper()
    selected_ticker = entered_ticker if entered_ticker else live_asset_picker.value
    api_key = os.getenv("Alpha_Vantage_API_KEY")

    if not api_key:
        live_quote = mo.callout(
            mo.md("The live market API key is missing. The product will not show an invented price."),
            kind="warn",
        )
    else:
        try:
            response = requests.get(
                "https://www.alphavantage.co/query",
                params={
                    "function": "GLOBAL_QUOTE",
                    "symbol": selected_ticker,
                    "apikey": api_key,
                },
                timeout=15,
            )
            response.raise_for_status()
            quote_data = response.json().get("Global Quote", {})
            price_text = quote_data.get("05. price")

            if price_text:
                live_quote = mo.vstack(
                    [
                        mo.md(f"### Live quote: {selected_ticker}"),
                        mo.md(f"**Price:** ${float(price_text):,.2f}"),
                        mo.md(
                            "Source: Alpha Vantage. Delayed or unavailable values should be treated as informational, not guaranteed."
                        ),
                    ]
                )
            else:
                live_quote = mo.callout(
                    mo.md("No live quote was returned. This may be a rate limit or unsupported ticker."),
                    kind="warn",
                )
        except requests.RequestException:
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
    return temp_asset_options, temp_asset_types, get_temp_asset_count, set_temp_asset_count


@app.cell
def _(temp_asset_options, temp_asset_types, get_temp_asset_count, mo):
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
    return portfolio_form


@app.cell
def _(mo, os, portfolio_form, requests, temp_asset_types):
    if portfolio_form.value is None:
        mo.md("Enter quantities and calculate the temporary portfolio.")
    else:
        _temp_portfolio_rows = []
        _temp_unavailable_rows = 0
        _temp_total_value = 0.0
        _temp_api_key = os.getenv("Alpha_Vantage_API_KEY")

        if not _temp_api_key:
            mo.callout(
                mo.md("The live market API key is missing. No portfolio values were calculated."),
                kind="warn",
            )
        else:
            for _row_number in range(1, 11):
                _selected_asset = portfolio_form.value.get(f"asset_{_row_number}")
                _custom_ticker = str(
                    portfolio_form.value.get(f"custom_ticker_{_row_number}", "")
                ).strip().upper()

                if _selected_asset == "__CUSTOM__" and _custom_ticker:
                    _ticker = _custom_ticker
                else:
                    _ticker = _selected_asset

                _quantity = portfolio_form.value.get(f"quantity_{_row_number}")

                if not _ticker or _ticker == "__CUSTOM__" or _quantity is None or _quantity <= 0:
                    continue

                try:
                    _temp_response = requests.get(
                        "https://www.alphavantage.co/query",
                        params={
                            "function": "GLOBAL_QUOTE",
                            "symbol": _ticker,
                            "apikey": _temp_api_key,
                        },
                        timeout=15,
                    )
                    _temp_response.raise_for_status()
                    _temp_quote_data = _temp_response.json().get("Global Quote", {})
                    _temp_price_text = _temp_quote_data.get("05. price")

                    if not _temp_price_text:
                        _temp_unavailable_rows += 1
                        continue

                    _temp_price = float(_temp_price_text)
                    _position_value = _quantity * _temp_price
                    _temp_total_value += _position_value

                    _temp_portfolio_rows.append(
                        {
                            "Asset": _ticker,
                            "Type": temp_asset_types.get(_ticker, "Other"),
                            "Quantity": _quantity,
                            "Live price": f"${_temp_price:,.2f}",
                            "Cost": f"${_position_value:,.2f}",
                        }
                    )
                except (requests.RequestException, ValueError):
                    _temp_unavailable_rows += 1

            if len(_temp_portfolio_rows) > 0:
                holdings_output = mo.ui.table(
                    _temp_portfolio_rows,
                    label="Temporary holdings",
                )
            else:
                holdings_output = mo.md("No valid holdings were calculated.")

            mo.vstack(
                [
                    holdings_output,
                    mo.md(f"## Estimated portfolio cost: ${_temp_total_value:,.2f}"),
                    mo.md(
                        f"Could not get a live quote for **{_temp_unavailable_rows}** selected assets."
                    ),
                    mo.md(
                        "This temporary portfolio exists only on the page. It is not saved and is not a trade recommendation."
                    ),
                ]
            )
    return


if __name__ == "__main__":
    app.run()
