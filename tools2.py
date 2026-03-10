import os
import requests
import yfinance as yf
from dotenv import load_dotenv

load_dotenv()

EXCHANGE_API_KEY = os.getenv("EXCHANGE_API_KEY")

# Country data: currency, indices, stock exchange HQ coordinates
COUNTRY_DATA = {
    "Japan": {
        "currency": "JPY",
        "currency_name": "Japanese Yen",
        "indices": {
            "Nikkei 225": "^N225",
            "TOPIX": "^TOPX",
        },
        "exchange": "Tokyo Stock Exchange",
        "maps_query": "Tokyo+Stock+Exchange+Japan",
        "lat": 35.6762,
        "lng": 139.6503,
    },
    "India": {
        "currency": "INR",
        "currency_name": "Indian Rupee",
        "indices": {
            "BSE Sensex": "^BSESN",
            "NSE Nifty 50": "^NSEI",
        },
        "exchange": "Bombay Stock Exchange / NSE",
        "maps_query": "Bombay+Stock+Exchange+Mumbai+India",
        "lat": 18.9322,
        "lng": 72.8347,
    },
    "USA": {
        "currency": "USD",
        "currency_name": "US Dollar",
        "indices": {
            "Dow Jones": "^DJI",
            "S&P 500": "^GSPC",
            "NASDAQ": "^IXIC",
        },
        "exchange": "New York Stock Exchange",
        "maps_query": "New+York+Stock+Exchange+Wall+Street",
        "lat": 40.7069,
        "lng": -74.0089,
    },
    "South Korea": {
        "currency": "KRW",
        "currency_name": "South Korean Won",
        "indices": {
            "KOSPI": "^KS11",
            "KOSDAQ": "^KQ11",
        },
        "exchange": "Korea Exchange",
        "maps_query": "Korea+Exchange+Seoul+South+Korea",
        "lat": 37.5665,
        "lng": 126.9780,
    },
    "China": {
        "currency": "CNY",
        "currency_name": "Chinese Yuan",
        "indices": {
            "Shanghai Composite": "000001.SS",
            "Hang Seng": "^HSI",
        },
        "exchange": "Shanghai Stock Exchange",
        "maps_query": "Shanghai+Stock+Exchange+China",
        "lat": 31.2304,
        "lng": 121.4737,
    },
    "UK": {
        "currency": "GBP",
        "currency_name": "British Pound Sterling",
        "indices": {
            "FTSE 100": "^FTSE",
            "FTSE 250": "^FTMC",
        },
        "exchange": "London Stock Exchange",
        "maps_query": "London+Stock+Exchange+UK",
        "lat": 51.5142,
        "lng": -0.0931,
    },
}


def get_exchange_rates(currency_code):
    """Fetch real-time exchange rates using ExchangeRate-API."""
    try:
        if EXCHANGE_API_KEY:
            url = f"https://v6.exchangerate-api.com/v6/{EXCHANGE_API_KEY}/latest/{currency_code}"
            response = requests.get(url, timeout=10).json()
            if response.get("result") == "success":
                rates = response["conversion_rates"]
                return {
                    "USD": round(rates.get("USD", 0), 6),
                    "INR": round(rates.get("INR", 0), 6),
                    "GBP": round(rates.get("GBP", 0), 6),
                    "EUR": round(rates.get("EUR", 0), 6),
                }

        # Fallback: use Yahoo Finance forex pairs
        pairs = {
            "USD": f"{currency_code}=X",
            "INR": f"{currency_code}INR=X",
            "GBP": f"{currency_code}GBP=X",
            "EUR": f"{currency_code}EUR=X",
        }
        # Special handling for USD base
        if currency_code == "USD":
            pairs = {
                "USD": None,
                "INR": "USDINR=X",
                "GBP": "USDGBP=X",
                "EUR": "USDEUR=X",
            }

        result = {}
        for target, ticker in pairs.items():
            if ticker is None:
                result[target] = 1.0
            else:
                try:
                    data = yf.Ticker(ticker)
                    price = data.fast_info.get("lastPrice") or data.history(period="1d")["Close"].iloc[-1]
                    result[target] = round(float(price), 6)
                except:
                    result[target] = "N/A"
        return result

    except Exception as e:
        return {"USD": "N/A", "INR": "N/A", "GBP": "N/A", "EUR": "N/A", "error": str(e)}


def get_stock_indices(country):
    """Fetch current values of stock indices using yfinance."""
    indices = COUNTRY_DATA[country]["indices"]
    result = {}
    for name, ticker in indices.items():
        try:
            data = yf.Ticker(ticker)
            hist = data.history(period="2d")
            if not hist.empty:
                current = round(hist["Close"].iloc[-1], 2)
                prev = round(hist["Close"].iloc[-2], 2) if len(hist) > 1 else current
                change = round(current - prev, 2)
                change_pct = round((change / prev) * 100, 2) if prev else 0
                result[name] = {
                    "value": current,
                    "change": change,
                    "change_pct": change_pct,
                    "ticker": ticker,
                }
            else:
                result[name] = {"value": "N/A", "change": 0, "change_pct": 0, "ticker": ticker}
        except Exception as e:
            result[name] = {"value": "Error", "change": 0, "change_pct": 0, "ticker": ticker}
    return result


def get_country_info(country):
    """Return all data for a country."""
    return COUNTRY_DATA.get(country, None)