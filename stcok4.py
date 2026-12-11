import json
import sys
import traceback
from pathlib import Path
from datetime import datetime
import yfinance as yf
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.align import Align
from rich.columns import Columns
from rich.prompt import Prompt, FloatPrompt, IntPrompt
from rich import box

console = Console()
FILE = Path("stocksense_data.json")
stocks = []

POPULAR_STOCKS = [
    ("RELIANCE.NS", "Reliance Industries Ltd"),
    ("TCS.NS", "Tata Consultancy Services"),
    ("HDFCBANK.NS", "HDFC Bank Ltd"),
    ("BHARTIARTL.NS", "Bharti Airtel Ltd"),
    ("ICICIBANK.NS", "ICICI Bank Ltd"),
    ("INFY.NS", "Infosys Ltd"),
    ("SBIN.NS", "State Bank of India"),
    ("HINDUNILVR.NS", "Hindustan Unilever Ltd"),
    ("ITC.NS", "ITC Ltd"),
    ("LT.NS", "Larsen & Toubro Ltd"),
    ("HCLTECH.NS", "HCL Technologies Ltd"),
    ("BAJFINANCE.NS", "Bajaj Finance Ltd"),
    ("SUNPHARMA.NS", "Sun Pharmaceutical Industries"),
    ("MARUTI.NS", "Maruti Suzuki India Ltd"),
    ("M&M.NS", "Mahindra & Mahindra Ltd"),
    ("KOTAKBANK.NS", "Kotak Mahindra Bank Ltd"),
    ("AXISBANK.NS", "Axis Bank Ltd"),
    ("WIPRO.NS", "Wipro Ltd"),
    ("ULTRACEMCO.NS", "UltraTech Cement Ltd"),
    ("TITAN.NS", "Titan Company Ltd"),
    ("NTPC.NS", "NTPC Ltd"),
    ("ONGC.NS", "Oil & Natural Gas Corporation"),
    ("TATAMOTORS.NS", "Tata Motors Ltd"),
    ("TATASTEEL.NS", "Tata Steel Ltd"),
    ("POWERGRID.NS", "Power Grid Corporation of India"),
    ("ADANIENT.NS", "Adani Enterprises Ltd"),
    ("ADANIPORTS.NS", "Adani Ports & SEZ Ltd"),
    ("COALINDIA.NS", "Coal India Ltd"),
    ("BAJAJFINSV.NS", "Bajaj Finserv Ltd"),
    ("ASIANPAINT.NS", "Asian Paints Ltd"),
    ("NESTLEIND.NS", "Nestle India Ltd"),
    ("JSWSTEEL.NS", "JSW Steel Ltd"),
    ("TECHM.NS", "Tech Mahindra Ltd"),
    ("INDUSINDBK.NS", "IndusInd Bank Ltd"),
    ("HINDALCO.NS", "Hindalco Industries Ltd"),
    ("GRASIM.NS", "Grasim Industries Ltd"),
    ("CIPLA.NS", "Cipla Ltd"),
    ("DRREDDY.NS", "Dr. Reddy's Laboratories"),
    ("ZOMATO.NS", "Zomato Ltd (Eternal)"),
    ("PAYTM.NS", "One97 Communications (Paytm)"),
    ("DMART.NS", "Avenue Supermarts (DMart)"),
    ("HAL.NS", "Hindustan Aeronautics Ltd"),
    ("BEL.NS", "Bharat Electronics Ltd"),
    ("IRCTC.NS", "IRCTC Ltd"),
    ("AAPL", "Apple Inc. (US)"),
    ("MSFT", "Microsoft Corporation (US)"),
    ("NVDA", "NVIDIA Corporation (US)"),
    ("GOOGL", "Alphabet Inc. / Google (US)"),
    ("TSLA", "Tesla Inc. (US)"),
]


def load_data():
    global stocks
    if FILE.exists():
        try:
            data = json.loads(FILE.read_text(encoding="utf-8"))
            stocks = data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            stocks = []


def save_data():
    FILE.write_text(json.dumps(stocks, indent=4), encoding="utf-8")


def money(value):
    return f"₹{value:,.2f}"


def calc_return_pct(stock):
    buy = stock.get("buy", 0)
    current = stock.get("current", 0)
    return ((current - buy) / buy * 100) if buy > 0 else 0.0


def fetch_history(symbol, period="5d", interval="1d"):
    try:
        data = yf.Ticker(symbol).history(period=period, interval=interval)
        return data.dropna(subset=["Close"]) if not data.empty else None
    except Exception:
        return None


def market_price(symbol):
    data = fetch_history(symbol)
    if data is None or data.empty:
        return None
    return float(data["Close"].iloc[-1])


def refresh_prices():
    changed = 0
    for stock in stocks:
        price = market_price(stock["symbol"])
        if price is not None:
            stock["current"] = price
            stock["updated"] = datetime.now().strftime("%d-%m-%Y %H:%M")
            changed += 1
    save_data()
    return changed


def heading():
    console.clear()
    logo = Text("STOCK", style="bold white") + Text("SENSE", style="bold bright_green")
    subtitle = Text("  •  REAL MARKET ANALYTICS (YAHOO FINANCE)", style="dim white")
    console.print(Panel(Align.center(Text.assemble(logo, subtitle)), border_style="bright_green", box=box.DOUBLE))


def totals():
    invested = sum(s["buy"] * s["qty"] for s in stocks)
    current = sum(s["current"] * s["qty"] for s in stocks)
    profit = current - invested
    rate = (profit / invested * 100) if invested > 0 else 0.0
    return invested, current, profit, rate


def dashboard():
    invested, current, profit, rate = totals()
    color = "green" if profit >= 0 else "red"
    cards = [
        Panel(Align.center(money(invested)), title="INVESTED", border_style="cyan"),
        Panel(Align.center(money(current)), title="MARKET VALUE", border_style="white"),
        Panel(Align.center(Text(money(profit), style=color)), title="PROFIT / LOSS", border_style=color),
        Panel(Align.center(Text(f"{rate:+.2f}%", style=color)), title="RETURN", border_style=color),
    ]
    console.print(Columns(cards, equal=True))


def arrow_select(title, options, show_dashboard=False, extra_table=None, page_size=14):
    if sys.platform == "win32":
        import msvcrt
        idx = 0
        total = len(options)
        while True:
            heading()
            if show_dashboard:
                dashboard()
            if extra_table is not None:
                extra_table()

            start = max(0, min(idx - page_size // 2, total - page_size))
            end = min(total, start + page_size)

            menu = Table.grid(padding=(0, 1))
            menu.add_column(style="bold bright_green", width=3)
            menu.add_column()

            if start > 0:
                menu.add_row(" ", f"[dim]↑ {start} more above...[/dim]")
            for i in range(start, end):
                opt = options[i]
                if i == idx:
                    menu.add_row("❯", f"[bold bright_green]{opt}[/bold bright_green]")
                else:
                    menu.add_row(" ", f"[dim]{opt}[/dim]")
            if end < total:
                menu.add_row(" ", f"[dim]↓ {total - end} more below...[/dim]")

            console.print(Panel(menu, title=f"{title} ({idx + 1}/{total})", border_style="bright_green"))
            console.print("[dim]Use ↑ / ↓ arrow keys to move, Enter to select[/dim]")

            key = msvcrt.getch()
            if key in (b"\x00", b"\xe0"):
                arrow = msvcrt.getch()
                if arrow == b"H":
                    idx = (idx - 1) % total
                elif arrow == b"P":
                    idx = (idx + 1) % total
            elif key == b"\r":
                return options[idx]
            elif key == b"\x03":
                raise KeyboardInterrupt

    for i, opt in enumerate(options, 1):
        console.print(f"{i}. {opt}")
    num = IntPrompt.ask("Choose number", default=1)
    return options[max(0, min(num - 1, len(options) - 1))]


def pick_company_symbol(action_title="SELECT A COMPANY"):
    mode = arrow_select(
        action_title,
        [
            "Browse all 49 companies (↑/↓ arrows)",
            "Search company list by name",
            "Type a custom Yahoo Finance symbol",
            "← Cancel",
        ],
    )
    if mode == "← Cancel":
        return None

    if mode == "Type a custom Yahoo Finance symbol":
        heading()
        console.print("[dim]Tip: Add .NS for NSE India (e.g. TATAPOWER.NS) or .BO for BSE[/dim]")
        sym = Prompt.ask("Enter symbol").strip().upper()
        return sym if sym else None

    filtered = POPULAR_STOCKS
    if mode == "Search company list by name":
        heading()
        query = Prompt.ask("Type company name or symbol (e.g. Tata, Bank, Reliance)").strip().lower()
        filtered = [
            (sym, name) for sym, name in POPULAR_STOCKS
            if query in sym.lower() or query in name.lower()
        ]
        if not filtered:
            console.print(f"[yellow]No companies matched '{query}'.[/yellow]")
            custom = Prompt.ask("Type exact Yahoo symbol instead (or Enter to cancel)", default="").strip().upper()
            return custom if custom else None

    company_options = [f"{sym:<15} │ {name}" for sym, name in filtered] + ["← Cancel"]
    picked = arrow_select(f"{action_title} (↑/↓)", company_options)
    if picked == "← Cancel":
        return None
    return picked.split("│")[0].strip()


def stock_table():
    table = Table(title="YOUR LIVE PORTFOLIO", box=box.ROUNDED, header_style="bold bright_green", border_style="grey50")
    for col in ["SYMBOL", "QTY", "BUY PRICE", "MARKET PRICE", "P/L", "RETURN", "UPDATED"]:
        table.add_column(col, justify="left" if col in ("SYMBOL", "UPDATED") else "right")

    for s in stocks:
        change = (s["current"] - s["buy"]) * s["qty"]
        rate = calc_return_pct(s)
        color = "green" if change >= 0 else "red"
        table.add_row(
            s["symbol"],
            str(s["qty"]),
            money(s["buy"]),
            money(s["current"]),
            f"[{color}]{money(change)}[/{color}]",
            f"[{color}]{rate:+.2f}%[/{color}]",
            s.get("updated", "-"),
        )

    if not stocks:
        table.add_row("No stocks added", "-", "-", "-", "-", "-", "-")
    console.print(table)


def add_stock():
    symbol = pick_company_symbol("ADD STOCK • CHOOSE COMPANY")
    if not symbol:
        return

    heading()
    console.print(f"[cyan]Fetching live price for {symbol}...[/cyan]")
    price = market_price(symbol)
    if price is None:
        console.print(f"[red]Could not find market data for '{symbol}'. Check symbol or internet.[/red]")
        return

    console.print(f"Current live price: [bold green]{money(price)}[/bold green]")
    try:
        buy = FloatPrompt.ask("Your buying price per share", default=round(price, 2))
        qty = IntPrompt.ask("Quantity", default=1)
        if buy <= 0 or qty <= 0:
            raise ValueError
    except ValueError:
        
