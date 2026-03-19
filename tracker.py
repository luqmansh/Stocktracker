import yfinance as yf
import json
import os

PORTFOLIO_FILE = "portfolio.json"

def fetch_price(ticker):
    stock = yf.Ticker(ticker)
    hist = stock.history(period="1d")
    price = round(float(hist["Close"].iloc[-1]), 2)
    return price

def load_portfolio(filepath=PORTFOLIO_FILE):
    if not os.path.exists(filepath):
        return {}
    with open(filepath, "r") as f:
        return json.load(f)

def save_portfolio(portfolio, filepath=PORTFOLIO_FILE):
    with open(filepath, "w") as f:
        json.dump(portfolio, f, indent=2)

def add_stock(portfolio, ticker, shares, buy_price):
    ticker = ticker.upper()
    portfolio[ticker] = {
        "shares": shares,
        "buy_price": buy_price
    }
    return portfolio

def remove_stock(portfolio, ticker):
    ticker = ticker.upper()
    if ticker in portfolio:
        del portfolio[ticker]
        return portfolio, True
    return portfolio, False

def calculate_pnl(shares, buy_price, current_price):
    cost = shares * buy_price
    value = shares * current_price
    gain = value - cost
    pct = (gain / cost) * 100
    return round(cost, 2), round(value, 2), round(gain, 2), round(pct, 2)

def view_portfolio(portfolio):
    if not portfolio:
        print("Portfolio is empty.")
        return
    print(f"\n{'TICKER':<8} {'SHARES':>8} {'BUY':>8} {'PRICE':>8} {'VALUE':>10} {'P&L':>12} {'%':>8}")
    print("-" * 68)
    for ticker, pos in portfolio.items():
        price = fetch_price(ticker)
        cost, value, gain, pct = calculate_pnl(pos["shares"], pos["buy_price"], price)
        gain_str = f"+{gain:.2f}" if gain >= 0 else f"{gain:.2f}"
        pct_str = f"+{pct:.2f}%" if pct >= 0 else f"{pct:.2f}%"
        print(f"{ticker:<8} {pos['shares']:>8} {pos['buy_price']:>8.2f} {price:>8.2f} {value:>10.2f} {gain_str:>12} {pct_str:>8}")
    print()

def main():
    portfolio = load_portfolio()
    print("Stock Portfolio Tracker — commands: view / add / remove / exit")
    while True:
        cmd = input("\n> ").strip().lower().split()
        if not cmd:
            continue
        if cmd[0] == "exit":
            break
        elif cmd[0] == "view":
            view_portfolio(portfolio)
        elif cmd[0] == "add":
            if len(cmd) != 4:
                print("Usage: add <TICKER> <shares> <buy_price>")
                continue
            portfolio = add_stock(portfolio, cmd[1], float(cmd[2]), float(cmd[3]))
            save_portfolio(portfolio)
            print(f"Added {cmd[1].upper()}")
        elif cmd[0] == "remove":
            if len(cmd) != 2:
                print("Usage: remove <TICKER>")
                continue
            portfolio, ok = remove_stock(portfolio, cmd[1])
            if ok:
                save_portfolio(portfolio)
                print(f"Removed {cmd[1].upper()}")
            else:
                print(f"{cmd[1].upper()} not found.")
        else:
            print("Unknown command. Try: view / add / remove / exit")

if __name__ == "__main__":
    main()