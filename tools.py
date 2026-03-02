# tools.py
import yfinance as yf
from langchain_core.tools import tool

@tool
def get_stock_price(ticker: str):
    """Pobiera aktualną cenę akcji dla symbolu (np. 'NVDA', 'AAPL')."""
    stock = yf.Ticker(ticker)
    hist = stock.history(period="1d")
    if hist.empty:
        return f"Błąd: Nie znaleziono danych dla symbolu {ticker}."
    price = hist['Close'].iloc[-1]
    return f"Cena {ticker} wynosi obecnie {round(price, 2)} USD."

@tool
def save_report_to_file(content: str, filename: str):
    """Zapisuje otrzymany tekst/raport do pliku na dysku."""
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Sukces: Raport został zapisany w pliku {filename}."
    except Exception as e:
        return f"Błąd podczas zapisu pliku: {str(e)}"