import marimo

__generated_with = "0.25.1"
app = marimo.App(width="full")


@app.cell
def _():
    import os

    import altair as alt
    import duckdb
    import marimo as mo
    import requests
    import yfinance as yf
    from dotenv import load_dotenv

    live_quote_cache = {}
    live_history_cache = {}

    load_dotenv(mo.notebook_dir() / ".env")
    return alt, duckdb, live_history_cache, live_quote_cache, mo, os, requests, yf


@app.cell
def _(mo):
    pia_styles = mo.Html(r"""
    <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Oswald:wght@500;600;700&display=swap');
            :root {
                --pia-green: #006644;
                --pia-forest: #003d2b;
                --pia-blue: #2f6f8f;
                --pia-soft-blue: #eff6f9;
                --pia-soft-green: #e8f0eb;
                --pia-ink: #242a27;
                --pia-muted: #68736d;
                --pia-border: #dfe5e1;
                --pia-bg: #fafbf9;
                --pia-gray: #f1f3f2;
            }
            html { scroll-behavior: smooth; scroll-padding-top: 84px; }
            body, .marimo {
                background: var(--pia-bg) !important;
                color: var(--pia-ink);
                font-family: 'Inter', 'Helvetica Neue', sans-serif;
            }
            .marimo .content-area { max-width: 1160px; margin: 0 auto; padding: 24px 0; }
            h1, h2, h3 { color: var(--pia-forest) !important; font-family: 'Oswald', 'Arial Narrow', sans-serif; font-weight: 600; }
            h1 { font-size: 1.8rem; margin: 3px 0 6px; }
            h2, h3 {
                font-size: 1.05rem !important;
                margin: 1.25rem 0 0.65rem !important;
                padding: 0.5rem 0.7rem;
                border-left: 3px solid var(--pia-green);
                background: #fff;
                border-radius: 0 4px 4px 0;
            }
            p, label, th, td, input, select, textarea, button { font-family: 'Inter', 'Helvetica Neue', sans-serif; }
            p { line-height: 1.55; }
            input:focus-visible, select:focus-visible, textarea:focus-visible, button:focus-visible {
                outline: 2px solid var(--pia-blue);
                outline-offset: 2px;
            }
            .pia-topbar {
                position: sticky;
                top: 0;
                z-index: 20;
                display: flex;
                flex-wrap: wrap;
                align-items: center;
                gap: 4px;
                box-sizing: border-box;
                width: 100%;
                padding: 8px 18px;
                border-bottom: 1px solid var(--pia-border);
                background: #fff;
            }
            .pia-brand { display: grid; gap: 2px; min-width: 180px; margin: 0 12px 0 0; }
            .pia-brand span { color: var(--pia-green); font-size: 0.75rem; font-weight: 700; }
            .pia-brand strong { color: var(--pia-forest); font-family: 'Oswald', 'Arial Narrow', sans-serif; font-size: 1.05rem; font-weight: 600; }
            .pia-brand small { color: var(--pia-muted); font-size: 0.68rem; line-height: 1.3; }
            .pia-topbar a {
                border-bottom: 2px solid transparent;
                border-radius: 4px 4px 0 0;
                color: #48534d;
                font-size: 0.8rem;
                font-weight: 600;
                padding: 8px 9px;
                text-decoration: none;
            }
            .pia-topbar a:hover, .pia-topbar a:focus-visible { background: var(--pia-gray); color: var(--pia-forest); }
            body:not(:has(:target)) .pia-topbar a[href='#overview'],
            body:has(#overview:target) .pia-topbar a[href='#overview'],
            body:has(#my-portfolio:target) .pia-topbar a[href='#my-portfolio'],
            body:has(#asset-analysis:target) .pia-topbar a[href='#asset-analysis'],
            body:has(#history:target) .pia-topbar a[href='#history'],
            body:has(#ai-insights:target) .pia-topbar a[href='#ai-insights'],
            body:has(#portfolio-builder:target) .pia-topbar a[href='#portfolio-builder'] {
                border-bottom-color: var(--pia-green);
                background: var(--pia-soft-green);
                color: var(--pia-forest);
            }
            .pia-anchor { height: 1px; scroll-margin-top: 84px; }
            .pia-hero {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 24px;
                padding: 18px 22px;
                border: 1px solid var(--pia-border);
                border-left: 5px solid var(--pia-green);
                border-radius: 6px;
                background: #fff;
            }
            .pia-eyebrow { color: var(--pia-green); font-size: 0.75rem; font-weight: 700; text-transform: uppercase; }
            .pia-hero p { margin: 0; color: var(--pia-muted); font-size: 0.9rem; }
            .pia-status-row { display: grid; gap: 7px; min-width: 215px; }
            .pia-status {
                display: flex;
                justify-content: space-between;
                gap: 12px;
                padding: 7px 10px;
                border: 1px solid #d5e4eb;
                border-radius: 4px;
                background: var(--pia-soft-blue);
                color: #425f6d;
                font-size: 0.72rem;
            }
            .pia-status strong { color: var(--pia-blue); }
            .pia-metrics { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin: 14px 0; }
            .pia-metric { display: grid; gap: 5px; padding: 13px 15px; border: 1px solid var(--pia-border); border-radius: 5px; background: #fff; }
            .pia-metric span { color: var(--pia-muted); font-size: 0.74rem; }
            .pia-metric strong { color: var(--pia-forest); font-size: 1.35rem; font-variant-numeric: tabular-nums; }
            table { width: 100%; border-collapse: separate !important; border-spacing: 0; border: 1px solid var(--pia-border); border-radius: 6px; overflow: hidden; background: #fff; }
            th { background: var(--pia-soft-green) !important; color: var(--pia-forest) !important; font-weight: 700 !important; }
            th, td { padding: 10px 12px !important; }
            tr:nth-child(even) td { background: #fafcfb; }
            button { border-radius: 5px !important; font-weight: 700 !important; }
            input, select, textarea { border-radius: 5px !important; }
            @media (max-width: 760px) {
                .pia-topbar {
                    position: sticky;
                    width: auto;
                    padding: 8px 10px;
                }
                .pia-brand { flex: 1 0 100%; margin: 0 4px 3px; }
                .pia-topbar a { padding: 7px 8px; font-size: 0.76rem; }
                .marimo .content-area { margin: 0 16px; padding: 16px 0; }
                .pia-hero { align-items: flex-start; flex-direction: column; padding: 16px; }
                .pia-status-row { width: 100%; }
                .pia-metrics { grid-template-columns: 1fr; }
            }
    </style>
    """)
    pia_overview = mo.md(r"""
        <nav class="pia-topbar" aria-label="Application sections">
            <div class="pia-brand">
                <span>BABSON</span>
                <strong>Investment Club</strong>
                <small>Portfolio Insight Assistant</small>
            </div>
            <a href="#overview">Overview</a>
            <a href="#my-portfolio">Portfolio</a>
            <a href="#asset-analysis">Asset Analysis</a>
            <a href="#history">History</a>
            <a href="#ai-insights">AI Insights</a>
            <a href="#portfolio-builder">Portfolio Builder</a>
        </nav>

        <div class="pia-hero" id="overview">
            <div>
                <div class="pia-eyebrow">Babson Investment Club</div>
                <h1>Portfolio Insight Assistant</h1>
                <p>An educational research tool for club members and public learners to explore simulated portfolios, check current quotes, build temporary portfolios, and review AI-supported insights.</p>
            </div>
            <div class="pia-status-row">
                <div class="pia-status"><span>Trade history</span><strong>Dated 2022</strong></div>
                <div class="pia-status"><span>Current quotes</span><strong>Yahoo Finance</strong></div>
            </div>
        </div>
    """)
    mo.vstack([pia_styles, pia_overview])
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

    return database, member_picker, has_portfolio, portfolio_picker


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
    member_picker,
    mo,
    portfolio_picker,
    selected_member,
    selected_portfolio,
    selected_portfolio_number,
):
    with duckdb.connect(str(database), read_only=True) as _connection:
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
                t.trade_id,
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

    portfolio_review = [
        mo.md(f"### {portfolio_name}"),
        mo.md(f"Member {member_id} | Portfolio {selected_portfolio_number}"),
        mo.md(f"**Strategy:** {selected_portfolio_row[4]}"),
        mo.md("Review the holdings and recent trades below before planning any future buy or sell action."),
    ]
    _grouped_holding_count = len(holdings_rows)
    _portfolio_join_missing_rows = history_source_count - joined_count
    portfolio_review.append(
        mo.Html(
            f'<div class="pia-metrics">'
            f'<div class="pia-metric"><span>Trade rows before join</span><strong>{history_source_count}</strong></div>'
            f'<div class="pia-metric"><span>Trade rows after join</span><strong>{joined_count}</strong></div>'
            f'<div class="pia-metric"><span>Trade-price matches</span><strong>{history_join_count} / {history_source_count}</strong></div>'
            f'</div>'
        )
    )
    if _portfolio_join_missing_rows > 0:
        portfolio_review.append(
            mo.callout(
                mo.md(
                    f"{_portfolio_join_missing_rows} trade rows have no matching portfolio or asset record and are omitted."
                ),
                kind="warn",
            )
        )

    holdings_table_rows = []
    for _row in holdings_rows:
        holdings_table_rows.append(
            {
                "Asset": _row[0],
                "Type": _row[1],
                "Sector": _row[2],
                "Net shares": _row[3],
                "Total trade value": f"${float(_row[4]):,.2f}",
                "Total fees": f"${float(_row[5]):,.2f}",
                "Trade count": _row[6],
            }
        )

    if len(holdings_table_rows) == 0:
        holdings_view = mo.md("This portfolio has no trades in the database.")
    else:
        holdings_view = mo.ui.table(holdings_table_rows)

    portfolio_section = [
        mo.Html('<div class="pia-anchor" id="my-portfolio"></div>'),
        mo.md("## Portfolio"),
        mo.hstack([member_picker, portfolio_picker], wrap=True),
    ]
    portfolio_section.extend(portfolio_review)
    portfolio_section.extend([mo.md("### Holdings"), holdings_view])

    mo.vstack(portfolio_section).style(
        {
            "background-color": "#ffffff",
            "border": "1px solid #dfe5e1",
            "border-radius": "6px",
            "gap": "8px",
            "padding": "18px 20px",
        }
    )
    return (
        history_join_count,
        history_rows,
        history_source_count,
        overselling_rows,
        recent_trade_rows,
    )


@app.cell
def _(history_join_count, history_source_count, mo, recent_trade_rows, overselling_rows):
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
    recent_trade_ids = []
    for _row in recent_trade_rows:
        recent_trade_ids.append(_row[0])
        trade_table_row = {
            "Trade date": _row[1],
            "Asset": _row[2],
            "Side": _row[3],
            "Quantity": _row[4],
            "Price per unit": f"${float(_row[5]):,.2f}",
            "Trade value": f"${float(_row[6]):,.2f}",
            "Fee": f"${float(_row[7]):,.2f}",
        }
        trade_table_rows.append(trade_table_row)

    if len(trade_table_rows) == 0:
        trade_view = mo.md("This portfolio has no trade history.")
    else:
        trade_view = mo.ui.table(
            trade_table_rows,
        )

    history_section = [
        mo.Html('<div class="pia-anchor" id="history"></div>'),
        mo.md("## History"),
        trade_view,
    ]
    _missing_history_rows = history_source_count - history_join_count
    if _missing_history_rows > 0:
        history_section.append(
            mo.callout(
                mo.md(
                    f"{_missing_history_rows} trade rows have no matching 2022 closing price and are omitted from the comparison."
                ),
                kind="warn",
            )
        )
    for _row in overselling_rows:
        if _row[0] in recent_trade_ids:
            history_section.append(
                mo.callout(
                    mo.md(
                        f"**Oversell warning:** Selling {_row[3]} shares of {_row[1]} on "
                        f"{_row[2]} left a balance of {_row[4]} shares."
                    ),
                    kind="danger",
                )
            )
    history_section.append(
        mo.md("Trade history shown is dated 2022.")
    )

    mo.vstack(history_section).style(
        {
            "background-color": "#ffffff",
            "border": "1px solid #dfe5e1",
            "border-radius": "6px",
            "gap": "10px",
            "padding": "16px 18px",
        }
    )
    return


@app.cell
def _(history_rows, mo):
    mo.md("### Price comparison")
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
            mo.md("Closing-price records shown are dated 2022."),
        ]
    ).style(
        {
            "background-color": "#ffffff",
            "border": "1px solid #dfe5e1",
            "border-radius": "6px",
            "gap": "10px",
            "padding": "16px 18px",
        }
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

    trend_range_picker = mo.ui.radio(
        options=["1 month", "6 months", "1 year"],
        value="1 year",
        inline=True,
        label="Trend range",
    )

    asset_assessment_button = mo.ui.run_button(
        label="Assess selected asset",
        tooltip="Request an educational assessment using the selected asset's available data.",
    )

    return asset_assessment_button, live_asset_picker, trend_range_picker, typed_ticker


@app.cell
def _(alt, live_asset_picker, live_history_cache, live_quote_cache, mo, trend_range_picker, typed_ticker, yf):
    entered_ticker = typed_ticker.value.strip().upper()
    selected_ticker = entered_ticker if entered_ticker else live_asset_picker.value
    period = {
        "1 month": "1mo",
        "6 months": "6mo",
        "1 year": "1y",
    }[trend_range_picker.value]
    history_cache_key = (selected_ticker, period)

    asset_history = live_history_cache.get(history_cache_key)
    if asset_history is None:
        try:
            asset_history = yf.Ticker(selected_ticker).history(
                period=period,
                interval="1d",
                auto_adjust=True,
            )
        except Exception:
            asset_history = None

    if asset_history is not None and not asset_history.empty:
        live_history_cache[history_cache_key] = asset_history
        _selected_quote_price = float(asset_history["Close"].iloc[-1])
        live_quote_cache[selected_ticker] = _selected_quote_price

        chart_data = asset_history[["Close"]].copy()
        chart_data["Date"] = asset_history.index.date
        chart_data = chart_data.reset_index(drop=True)[["Date", "Close"]]

        chart = (
            alt.Chart(chart_data)
            .mark_line(
                color="#006644",
                strokeWidth=2.2,
                point=alt.OverlayMarkDef(filled=True, fill="white", size=28),
            )
            .encode(
                x=alt.X(
                    "Date:T",
                    title="Date",
                    axis=alt.Axis(format="%b %Y", tickCount=6),
                ),
                y=alt.Y(
                    "Close:Q",
                    title="Closing price (USD)",
                    scale=alt.Scale(zero=False, nice=True),
                    axis=alt.Axis(format="$,.2f", tickCount=5),
                ),
                tooltip=[
                    alt.Tooltip("Date:T", title="Date", format="%b %d, %Y"),
                    alt.Tooltip("Close:Q", title="Closing price", format="$,.2f"),
                ],
            )
            .properties(
                title=f"{selected_ticker} | Daily closing prices, past {trend_range_picker.value}",
                height=260,
                width="container",
            )
            .configure_axis(
                gridColor="#dfe5e1",
                gridOpacity=0.75,
                domainColor="#dfe5e1",
                labelColor="#68736d",
                titleColor="#48534d",
            )
            .configure_title(
                anchor="start",
                color="#003d2b",
                font="Inter",
                fontSize=13,
            )
        )
        trend_chart = mo.ui.altair_chart(
            chart,
            chart_selection="point",
            legend_selection=False,
        )
        live_quote = mo.vstack(
            [
                mo.md(f"**Latest quote: {selected_ticker}**"),
                mo.md(f"**Price:** ${_selected_quote_price:,.2f}"),
                mo.md("Yahoo Finance data may be delayed."),
            ]
        )
    else:
        trend_chart = None
        _cached_quote_price = live_quote_cache.get(selected_ticker)
        if _cached_quote_price is None:
            live_quote = mo.callout(
                mo.md("No recent quote or price trend is available for this ticker."),
                kind="warn",
            )
        else:
            live_quote = mo.vstack(
                [
                    mo.md(f"**Latest quote: {selected_ticker}**"),
                    mo.md(f"**Price:** ${_cached_quote_price:,.2f}"),
                    mo.callout(
                        mo.md("The price trend is unavailable right now."),
                        kind="warn",
                    ),
                ]
            )

    selected_trend_range = trend_range_picker.value
    return asset_history, live_quote, selected_ticker, selected_trend_range, trend_chart


@app.cell
def _(
    asset_assessment_button,
    asset_history,
    database,
    duckdb,
    mo,
    os,
    requests,
    selected_ticker,
    selected_trend_range,
):
    if not asset_assessment_button.value:
        asset_ai_output = mo.md("Run an educational assessment of the selected asset.")
    elif asset_history is None or asset_history.empty:
        asset_ai_output = mo.callout(
            mo.md("A price assessment is unavailable because no recent history was returned."),
            kind="warn",
        )
    else:
        with duckdb.connect(str(database), read_only=True) as _connection:
            asset_metadata = _connection.execute(
                """
                SELECT a.asset_name, a.asset_type, coalesce(a.sector, 'Not listed')
                FROM assets AS a
                JOIN asset_tickers AS tk ON tk.asset_id = a.asset_id
                WHERE tk.ticker = ? AND tk.valid_to IS NULL
                LIMIT 1
                """,
                [selected_ticker],
            ).fetchone()

        if asset_metadata is None:
            _asset_name = selected_ticker
            _asset_type = "Not listed in the course database"
            _sector = "Not listed"
        else:
            _asset_name = asset_metadata[0]
            _asset_type = asset_metadata[1]
            _sector = asset_metadata[2]

        _first_close = float(asset_history["Close"].iloc[0])
        _latest_close = float(asset_history["Close"].iloc[-1])
        _period_change = (
            (_latest_close - _first_close) / _first_close * 100
            if _first_close != 0
            else None
        )
        _period_change_text = f"{_period_change:.2f}%" if _period_change is not None else "Unavailable"
        _history_start = asset_history.index[0].date()
        _history_end = asset_history.index[-1].date()
        _range_low = float(asset_history["Close"].min())
        _range_high = float(asset_history["Close"].max())
        _openrouter_key = os.getenv("OPENROUTER_API_KEY")

        if not _openrouter_key:
            asset_ai_output = mo.callout(
                mo.md("The AI API key is missing. No asset assessment was generated."),
                kind="warn",
            )
        else:
            asset_prompt = (
                "Give an educational assessment of this asset, not personalized financial advice. "
                "Use only the supplied facts. Do not invent company details, predict returns, or give a buy or sell instruction. "
                "Explain that the observed price change is not a forecast.\n\n"
                f"Asset: {_asset_name} ({selected_ticker})\n"
                f"Type: {_asset_type}\n"
                f"Sector: {_sector}\n"
                f"Yahoo Finance daily closing-price range: {selected_trend_range}, {_history_start} to {_history_end}\n"
                f"First close: ${_first_close:,.2f}\n"
                f"Latest close: ${_latest_close:,.2f}\n"
                f"Change over this displayed range: {_period_change_text}\n"
                f"Lowest close in displayed range: ${_range_low:,.2f}\n"
                f"Highest close in displayed range: ${_range_high:,.2f}\n\n"
                "Use these headings: Observed data, What it may indicate, Risks and limitations, What to research next. "
                "Clearly distinguish the supplied price facts from interpretation."
            )

            try:
                asset_ai_response = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {_openrouter_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "deepseek/deepseek-v4.1-flash-1017",
                        "messages": [
                            {"role": "system", "content": "You provide educational asset research, not financial advice."},
                            {"role": "user", "content": asset_prompt},
                        ],
                        "temperature": 0.2,
                    },
                    timeout=30,
                )
                asset_ai_response.raise_for_status()
                asset_ai_answer = asset_ai_response.json()["choices"][0]["message"]["content"]

                if isinstance(asset_ai_answer, str) and asset_ai_answer.strip():
                    asset_ai_output = mo.vstack(
                        [
                            mo.accordion(
                                {"AI asset assessment": mo.md(asset_ai_answer)},
                                expanded=True,
                            ),
                            mo.md("Educational research only. Yahoo Finance data may be delayed."),
                        ]
                    )
                else:
                    asset_ai_output = mo.callout(
                        mo.md("The AI provider returned an empty assessment."),
                        kind="warn",
                    )
            except requests.HTTPError as _http_error:
                _status_code = _http_error.response.status_code if _http_error.response is not None else "unknown"
                asset_ai_output = mo.callout(
                    mo.md(f"The AI provider returned HTTP {_status_code}. The assessment was not completed."),
                    kind="warn",
                )
            except requests.RequestException:
                asset_ai_output = mo.callout(
                    mo.md("The AI provider could not be reached. The assessment was not completed."),
                    kind="warn",
                )
            except (KeyError, IndexError):
                asset_ai_output = mo.callout(
                    mo.md("The AI provider returned an unexpected response."),
                    kind="warn",
                )

    return (asset_ai_output,)


@app.cell
def _(
    asset_ai_output,
    asset_assessment_button,
    live_asset_picker,
    live_quote,
    mo,
    selected_ticker,
    selected_trend_range,
    trend_chart,
    trend_range_picker,
    typed_ticker,
):
    selected_chart_rows = trend_chart.value if trend_chart is not None else None
    if selected_chart_rows is not None and not selected_chart_rows.empty:
        selected_chart_row = selected_chart_rows.iloc[0]
        selected_chart_date = selected_chart_row["Date"].strftime("%b %d, %Y")
        selected_chart_price = float(selected_chart_row["Close"])
        point_details = mo.callout(
            mo.md(
                f"**{selected_ticker}** on **{selected_chart_date}** closed at "
                f"**${selected_chart_price:,.2f}**."
            ),
            kind="info",
        )
    elif trend_chart is not None:
        point_details = mo.md("Click a point on the line to see its date and closing price.")
    else:
        point_details = None

    asset_analysis_content = [
        mo.Html('<div class="pia-anchor" id="asset-analysis"></div>'),
        mo.md("## Asset Analysis"),
        mo.hstack([live_asset_picker, typed_ticker, trend_range_picker, asset_assessment_button], wrap=True),
        live_quote,
        asset_ai_output,
    ]
    if trend_chart is not None:
        asset_analysis_content.append(
            mo.md(f"Daily Yahoo Finance closing prices for the past {selected_trend_range}; quotes may be delayed.")
        )
        asset_analysis_content.append(trend_chart)
        asset_analysis_content.append(point_details)

    mo.vstack(asset_analysis_content).style(
        {
            "background-color": "#ffffff",
            "border": "1px solid #dfe5e1",
            "border-radius": "6px",
            "gap": "10px",
            "padding": "14px 18px",
        }
    )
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

    return get_temp_asset_count, temp_asset_options, temp_asset_types, add_asset_button


@app.cell
def _(database, duckdb):
    with duckdb.connect(str(database), read_only=True) as _connection:
        comparison_trade_count = _connection.execute(
            "SELECT count(*) FROM trades"
        ).fetchone()[0]
        comparison_portfolio_join_count = _connection.execute(
            """
            SELECT count(*)
            FROM trades AS t
            JOIN portfolios AS p ON p.portfolio_id = t.portfolio_id
            """
        ).fetchone()[0]
        comparison_asset_join_count = _connection.execute(
            """
            SELECT count(*)
            FROM trades AS t
            JOIN portfolios AS p ON p.portfolio_id = t.portfolio_id
            JOIN assets AS a ON a.asset_id = t.asset_id
            """
        ).fetchone()[0]
        comparison_ticker_join_count = _connection.execute(
            """
            SELECT count(*)
            FROM trades AS t
            JOIN portfolios AS p ON p.portfolio_id = t.portfolio_id
            JOIN assets AS a ON a.asset_id = t.asset_id
            JOIN asset_tickers AS tk ON tk.asset_id = a.asset_id
                AND tk.valid_to IS NULL
            """
        ).fetchone()[0]

        _comparison_rows = _connection.execute(
            """
            SELECT
                p.portfolio_id,
                p.portfolio_name,
                a.asset_name,
                tk.ticker,
                coalesce(a.sector, 'N/A') AS sector,
                sum(
                    CASE
                        WHEN t.trade_side = 'BUY' THEN t.quantity
                        WHEN t.trade_side = 'SELL' THEN -t.quantity
                        ELSE 0
                    END
                ) AS net_shares
            FROM portfolios AS p
            JOIN trades AS t ON t.portfolio_id = p.portfolio_id
            JOIN assets AS a ON a.asset_id = t.asset_id
            JOIN asset_tickers AS tk ON tk.asset_id = a.asset_id
                AND tk.valid_to IS NULL
            GROUP BY p.portfolio_id, p.portfolio_name, a.asset_name, tk.ticker, a.sector
            HAVING sum(
                CASE
                    WHEN t.trade_side = 'BUY' THEN t.quantity
                    WHEN t.trade_side = 'SELL' THEN -t.quantity
                    ELSE 0
                END
            ) > 0
            ORDER BY p.portfolio_id, a.asset_name
            """
        ).fetchall()

    example_portfolios = []
    for _row in _comparison_rows:
        _portfolio_id = _row[0]
        if len(example_portfolios) == 0 or example_portfolios[-1]["portfolio_id"] != _portfolio_id:
            example_portfolios.append(
                {
                    "portfolio_id": _portfolio_id,
                    "portfolio_name": _row[1],
                    "assets": [],
                    "tickers": [],
                }
            )

        _example_portfolio = example_portfolios[-1]
        _example_portfolio["assets"].append(
            {
                "name": _row[2],
                "ticker": _row[3],
                "sector": _row[4],
                "net_shares": _row[5],
            }
        )
        _example_portfolio["tickers"].append(_row[3])

    return example_portfolios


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

    return (portfolio_form,)


@app.cell
def _(add_asset_button, example_portfolios, live_quote_cache, mo, portfolio_form, temp_asset_types, yf):
    temp_portfolio_rows = []
    temp_total_value = 0.0
    temp_comparison_summary = "No temporary portfolio comparison has been generated."
    comparison_view = mo.md("Calculate a temporary portfolio to compare it with synthetic examples.")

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
                    "Estimated market value": f"${position_value:,.2f}",
                }
            )

        if len(temp_portfolio_rows) > 0:
            holdings_output = mo.ui.table(
                temp_portfolio_rows,
                label="Temporary holdings",
            )

            temporary_tickers = []
            for _holding in temp_portfolio_rows:
                if _holding["Asset"] not in temporary_tickers:
                    temporary_tickers.append(_holding["Asset"])

            closest_portfolio = None
            closest_shared_tickers = []
            closest_union_count = 0
            closest_score = -1.0
            for _example in example_portfolios:
                _shared_tickers = []
                _union_tickers = []
                for _ticker in temporary_tickers:
                    if _ticker in _example["tickers"]:
                        _shared_tickers.append(_ticker)
                    if _ticker not in _union_tickers:
                        _union_tickers.append(_ticker)
                for _ticker in _example["tickers"]:
                    if _ticker not in _union_tickers:
                        _union_tickers.append(_ticker)

                _score = len(_shared_tickers) / len(_union_tickers) if _union_tickers else 0.0
                if _score > closest_score:
                    closest_portfolio = _example
                    closest_shared_tickers = _shared_tickers
                    closest_union_count = len(_union_tickers)
                    closest_score = _score

            if closest_portfolio is not None:
                _shared_text = ", ".join(closest_shared_tickers) if closest_shared_tickers else "None"
                _additional_assets = []
                for _asset in closest_portfolio["assets"]:
                    if _asset["ticker"] not in temporary_tickers:
                        _additional_assets.append(
                            f"{_asset['name']} ({_asset['ticker']}, {_asset['sector']})"
                        )

                _additional_text = ", ".join(_additional_assets) if _additional_assets else "None"
                temp_comparison_summary = (
                    f"Closest synthetic example: {closest_portfolio['portfolio_name']}. "
                    f"Shared tickers: {_shared_text}. "
                    f"Ticker overlap: {len(closest_shared_tickers)} of {closest_union_count} distinct tickers "
                    f"({closest_score:.0%}). "
                    f"Other assets in the example: {_additional_text}."
                )
                comparison_view = mo.vstack(
                    [
                        mo.md("### Compare with a synthetic portfolio"),
                        mo.md(f"**Closest example:** {closest_portfolio['portfolio_name']}"),
                        mo.md(
                            f"**Shared tickers:** {_shared_text} "
                            f"({len(closest_shared_tickers)} of {closest_union_count} total tickers, "
                            f"{closest_score:.0%} overlap)."
                        ),
                        mo.md(
                            f"**Additional assets in this example:** {_additional_text}. "
                            "These are comparison references, not buy recommendations."
                        ),
                        mo.md(
                            "This comparison measures ticker overlap only; it does not compare returns or risk."
                        ),
                    ]
                )
        else:
            holdings_output = mo.md("No valid holdings were calculated.")

        calculation_output = mo.vstack(
            [
                holdings_output,
                mo.md(f"## Estimated portfolio market value: ${temp_total_value:,.2f}"),
                comparison_view,
                mo.md(
                    f"Could not get a live quote for **{unavailable_rows}** selected assets: "
                    f"{', '.join(unavailable_tickers)}."
                ),
                mo.md(
                    "This temporary portfolio exists only on the page. It is not saved and is not a trade recommendation."
                ),
            ]
        )

    mo.vstack(
        [
            mo.Html('<div class="pia-anchor" id="portfolio-builder"></div>'),
            mo.md("## Portfolio Builder"),
            mo.md("Temporary portfolio. It is not saved as a club portfolio."),
            mo.hstack([add_asset_button]),
            portfolio_form,
            calculation_output,
        ]
    ).style(
        {
            "background-color": "#ffffff",
            "border": "1px solid #dfe5e1",
            "border-radius": "6px",
            "padding": "16px 18px",
        }
    )
    return temp_comparison_summary, temp_portfolio_rows, temp_total_value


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
        "response_mode": mo.ui.dropdown(
            options=["Concise", "Detailed", "Verbose"],
            value="Concise",
            label="Response depth",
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
        "**Response depth:** {response_mode}\n\n"
        "**Time horizon:** {time_horizon}\n\n"
        "**Risk comfort:** {risk_comfort}\n\n"
        "**Additional request:**\n\n{review_request}"
    ).batch(**ai_fields).form(submit_button_label="Get AI portfolio advice")

    mo.vstack(
        [
            mo.Html('<div class="pia-anchor" id="ai-insights"></div>'),
            mo.md("## AI Insights"),
            ai_form,
        ]
    ).style(
        {
            "background-color": "#ffffff",
            "border": "1px solid #c8d8ce",
            "border-left": "4px solid #006644",
            "border-radius": "6px",
            "gap": "10px",
            "padding": "18px 20px",
        }
    )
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
    temp_comparison_summary,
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
            _response_mode = ai_form.value["response_mode"]
            _time_horizon = ai_form.value["time_horizon"]
            _risk_comfort = ai_form.value["risk_comfort"]

            if _response_mode == "Concise":
                _response_mode_guidance = "Give the key conclusion and the most important evidence in a few short points."
            elif _response_mode == "Detailed":
                _response_mode_guidance = "Explain each conclusion with the supplied supporting evidence and limitations."
            else:
                _response_mode_guidance = "Cover all supplied evidence, comparison details, strengths, risks, and limitations without adding unsupported facts."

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
                        _value_text = str(_row["Estimated market value"]).replace("$", "").replace(",", "")
                        try:
                            _market_value = float(_value_text)
                            _allocation = _market_value / temp_total_value * 100 if temp_total_value > 0 else 0.0
                        except ValueError:
                            _allocation = 0.0

                        _allocation_lines.append(
                            f"- {_row['Asset']}: {_row['Type']}, {_row['Quantity']} shares, "
                            f"latest price {_row['Live price']}, estimated market value "
                            f"{_row['Estimated market value']} ({_allocation:.1f}% of portfolio)"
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
            _comparison_context = (
                temp_comparison_summary
                if _advice_source == "Review my temporary portfolio"
                else "No temporary portfolio comparison was requested."
            )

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
                f"Response mode: {_response_mode}\n"
                f"Response mode guidance: {_response_mode_guidance}\n"
                f"User request: {_review_request}\n"
                f"Advice source: {_advice_source}\n"
                f"Portfolio or holding context:\n{_portfolio_summary}\n\n"
                f"Closest synthetic portfolio comparison:\n{_comparison_context}\n\n"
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
                "If a synthetic portfolio comparison is supplied, compare ticker overlap only; do not infer similar performance or risk. "
                "Describe additional example holdings as research topics, not buy recommendations.\n\n"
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
                "Explanation style controls vocabulary and teaching tone; response mode controls length. "
                "Concise means at most 6 bullets total. Detailed means at most 10 bullets total. "
                "Verbose covers all supplied evidence while remaining easy to scan. "
                "A Detailed beginner guide may explain terms, but must not add unsupported facts.\n\n"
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

                if isinstance(ai_answer, str) and ai_answer.strip():
                    ai_sections = {}
                    _current_section = None
                    _section_lines = []
                    for _line in ai_answer.splitlines():
                        if _line.startswith("## "):
                            if _current_section is not None:
                                ai_sections[_current_section] = "\n".join(_section_lines).strip()
                            _current_section = _line[3:].strip()
                            _section_lines = []
                        elif _current_section is not None:
                            _section_lines.append(_line)
                    if _current_section is not None:
                        ai_sections[_current_section] = "\n".join(_section_lines).strip()

                    ai_response_view = (
                        mo.accordion(ai_sections, multiple=True)
                        if ai_sections
                        else mo.md(ai_answer)
                    )
                    ai_output = mo.vstack(
                        [
                            mo.md("### AI assessment"),
                            ai_response_view,
                            mo.md("Educational analysis only. It is not financial advice or a trade instruction."),
                        ]
                    )
                else:
                    ai_output = mo.callout(
                        mo.md("The AI provider returned an empty response. No analysis was generated."),
                        kind="warn",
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

    mo.vstack([ai_output]).style(
        {
            "background-color": "#ffffff",
            "border": "1px solid #c8d8ce",
            "border-left": "4px solid #006644",
            "border-radius": "6px",
            "padding": "18px 20px",
        }
    )
    return


if __name__ == "__main__":
    app.run()
