import pytest
from unittest.mock import patch
import pandas as pd
from tracker import fetch_price, add_stock, remove_stock, calculate_pnl, load_portfolio, save_portfolio

# ── calculate_pnl ──────────────────────────────────────────────────────────

def test_pnl_profit():
    cost, value, gain, pct = calculate_pnl(10, 150.00, 200.00)
    assert gain == 500.00
    assert pct == 33.33

def test_pnl_loss():
    cost, value, gain, pct = calculate_pnl(10, 200.00, 150.00)
    assert gain == -500.00
    assert pct == -25.00

def test_pnl_breakeven():
    cost, value, gain, pct = calculate_pnl(10, 150.00, 150.00)
    assert gain == 0.00
    assert pct == 0.00

def test_pnl_cost_basis():
    cost, value, gain, pct = calculate_pnl(10, 150.00, 200.00)
    assert cost == 1500.00

def test_pnl_market_value():
    cost, value, gain, pct = calculate_pnl(10, 150.00, 200.00)
    assert value == 2000.00

# ── add_stock ──────────────────────────────────────────────────────────────

def test_add_new_ticker():
    portfolio = {}
    result = add_stock(portfolio, "AAPL", 10, 150.00)
    assert "AAPL" in result

def test_add_ticker_uppercased():
    portfolio = {}
    result = add_stock(portfolio, "aapl", 10, 150.00)
    assert "AAPL" in result

def test_add_shares_stored():
    portfolio = {}
    result = add_stock(portfolio, "AAPL", 10, 150.00)
    assert result["AAPL"]["shares"] == 10

def test_add_buy_price_stored():
    portfolio = {}
    result = add_stock(portfolio, "AAPL", 10, 150.00)
    assert result["AAPL"]["buy_price"] == 150.00

def test_add_multiple_tickers():
    portfolio = {}
    portfolio = add_stock(portfolio, "AAPL", 10, 150.00)
    portfolio = add_stock(portfolio, "TSLA", 5, 200.00)
    assert len(portfolio) == 2

# ── remove_stock ───────────────────────────────────────────────────────────

def test_remove_existing():
    portfolio = {"AAPL": {"shares": 10, "buy_price": 150.00}}
    portfolio, ok = remove_stock(portfolio, "AAPL")
    assert ok is True
    assert "AAPL" not in portfolio

def test_remove_missing():
    portfolio = {"AAPL": {"shares": 10, "buy_price": 150.00}}
    portfolio, ok = remove_stock(portfolio, "TSLA")
    assert ok is False

def test_remove_uppercased():
    portfolio = {"AAPL": {"shares": 10, "buy_price": 150.00}}
    portfolio, ok = remove_stock(portfolio, "aapl")
    assert ok is True

def test_remove_leaves_others():
    portfolio = {"AAPL": {"shares": 10, "buy_price": 150.00}, "TSLA": {"shares": 5, "buy_price": 200.00}}
    portfolio, ok = remove_stock(portfolio, "AAPL")
    assert "TSLA" in portfolio

# ── load / save portfolio ──────────────────────────────────────────────────

def test_load_missing_file(tmp_path):
    result = load_portfolio(str(tmp_path / "portfolio.json"))
    assert result == {}

def test_save_and_load_roundtrip(tmp_path):
    filepath = str(tmp_path / "portfolio.json")
    data = {"AAPL": {"shares": 10, "buy_price": 150.00}}
    save_portfolio(data, filepath)
    result = load_portfolio(filepath)
    assert result == data

def test_save_overwrites(tmp_path):
    filepath = str(tmp_path / "portfolio.json")
    save_portfolio({"AAPL": {"shares": 10, "buy_price": 150.00}}, filepath)
    save_portfolio({"TSLA": {"shares": 5, "buy_price": 200.00}}, filepath)
    result = load_portfolio(filepath)
    assert "AAPL" not in result
    assert "TSLA" in result

# ── fetch_price (mocked) ───────────────────────────────────────────────────

@patch("tracker.yf.Ticker")
def test_fetch_price_returns_float(mock_ticker):
    mock_ticker.return_value.history.return_value = pd.DataFrame({"Close": [249.94]})
    price = fetch_price("AAPL")
    assert price == 249.94

@patch("tracker.yf.Ticker")
def test_fetch_price_rounds_to_two(mock_ticker):
    mock_ticker.return_value.history.return_value = pd.DataFrame({"Close": [249.9567]})
    price = fetch_price("AAPL")
    assert price == 250.00

@patch("tracker.yf.Ticker")
def test_fetch_price_calls_history(mock_ticker):
    mock_ticker.return_value.history.return_value = pd.DataFrame({"Close": [100.00]})
    fetch_price("AAPL")
    mock_ticker.return_value.history.assert_called_once_with(period="1d")

@patch("tracker.yf.Ticker")
def test_fetch_price_rounds_to_two(mock_ticker):
    mock_ticker.return_value.history.return_value = pd.DataFrame({"Close": [249.9567]})
    price = fetch_price("AAPL")
    assert price == 249.96