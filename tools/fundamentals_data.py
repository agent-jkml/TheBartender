import yfinance as yf
import os
import requests


def get_fundamental_metrics_yfinance(ticker):
    try:
        stock = yf.Ticker(ticker)
        info = stock.info

        return {
            "revenue_growth_5y": info.get("fiveYearAvgDividendYield", "N/A"),
            "net_margin": info.get("netMargins", "N/A"),
            "roe": info.get("returnOnEquity", "N/A"),
            "pe_ratio": info.get("trailingPE", "N/A"),
            "de_ratio": info.get("debtToEquity", "N/A"),
            "free_cash_flow": info.get("freeCashflow", "N/A"),
            "dcf_value": "N/A",  # Add from FMP if needed
            "current_price": info.get("currentPrice", "N/A"),
        }
    except Exception as e:
        print(f"Error fetching fundamentals: {e}")
        return None


FMP_API_KEY = os.getenv("FMP_API_KEY")


def safe_get_json(url):
    try:
        res = requests.get(url)
        res.raise_for_status()
        data = res.json()
        if isinstance(data, list) and len(data) == 0:
            raise ValueError("Empty list returned")
        return data[0] if isinstance(data, list) else data
    except Exception as e:
        print(f"❌ Failed fetching: {url}")
        print(f"  ↳ Reason: {e}")
        return None


def get_fundamental_metrics(ticker):
    base = "https://financialmodelingprep.com/api/v3"

    profile = safe_get_json(f"{base}/profile/{ticker}?apikey={FMP_API_KEY}")
    ratios = safe_get_json(f"{base}/ratios-ttm/{ticker}?apikey={FMP_API_KEY}")
    growth = safe_get_json(f"{base}/financial-growth/{ticker}?apikey={FMP_API_KEY}")
    cashflow = safe_get_json(
        f"{base}/cash-flow-statement/{ticker}?limit=1&apikey={FMP_API_KEY}"
    )
    dcf = safe_get_json(f"{base}/discounted-cash-flow/{ticker}?apikey={FMP_API_KEY}")

    if not all([profile, ratios, growth, cashflow, dcf]):
        print("⚠️ One or more endpoints failed.")
        return None

    return {
        "revenue_growth_5y": growth.get("revenueGrowth"),
        "net_margin": ratios.get("netProfitMarginTTM"),
        "roe": ratios.get("returnOnEquityTTM"),
        "pe_ratio": profile.get("pe"),
        "de_ratio": ratios.get("debtEquityRatioTTM"),
        "free_cash_flow": cashflow.get("freeCashFlow"),
        "dcf_value": dcf.get("dcf"),
        "current_price": profile.get("price"),
    }
