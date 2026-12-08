import re
import xml.etree.ElementTree as ET
from decimal import Decimal
import requests
import yfinance as yf
from bs4 import BeautifulSoup
from .models import Asset


def update_all_prices():
    """Обновляет рыночные цены для всех активов (США и KASE)."""
    assets = Asset.objects.all()
    updated_count = 0

    for asset in assets:
        if asset.exchange == 'US':
            price = fetch_us_price(asset.ticker)
        elif asset.exchange == 'KASE':
            price = fetch_kase_price(asset.ticker)
        else:
            price = None

        if price is not None and price > 0:
            asset.current_price = price
            asset.save()
            updated_count += 1

    return updated_count


import re
import xml.etree.ElementTree as ET
from decimal import Decimal
import requests
import yfinance as yf
from bs4 import BeautifulSoup
from .models import Asset

def update_all_prices():
    """Обновляет рыночные цены для всех активов (США и KASE)."""
    assets = Asset.objects.all()
    updated_count = 0

    for asset in assets:
        if asset.exchange == 'US':
            price = fetch_us_price(asset.ticker)
        elif asset.exchange == 'KASE':
            price = fetch_kase_price(asset.ticker)
        else:
            price = None

        if price is not None and price > 0:
            asset.current_price = price
            asset.save()
            updated_count += 1

    return updated_count

def fetch_us_price(ticker):
    """Получает цену акции США через историю торгов Yahoo Finance."""
    clean_ticker = ticker.upper().replace('.US', '').strip()
    try:
        stock = yf.Ticker(clean_ticker)
        # Берем цену закрытия за последние 5 торговых дней (работает даже в выходные и ночью)
        hist = stock.history(period="5d")
        if not hist.empty and 'Close' in hist.columns:
            last_close = hist['Close'].dropna().iloc[-1]
            return Decimal(str(round(float(last_close), 4)))
    except Exception as e:
        print(f"[US Error] Не удалось обновить {ticker}: {e}")
    return None

def fetch_kase_price(ticker):
    """Получает цену акции из JSON-API торгов KASE."""
    clean_ticker = ticker.upper().replace('.KZ', '').strip()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json, text/plain, */*"
    }
    try:
        # Официальный JSON-эндпоинт торгов акциями на KASE
        api_url = "https://kase.kz" + f"/api/instruments/shares/{clean_ticker}"
        resp = requests.get(api_url, headers=headers, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            # Проверяем возможные поля с последней ценой сделки
            for key in ('last_price', 'lastPrice', 'close', 'price', 'last_deal_price'):
                if key in data and data[key]:
                    return Decimal(str(round(float(data[key]), 4)))
    except Exception as e:
        print(f"[KASE API Error] {ticker}: {e}")
    return None

def get_usd_kzt_rate():
    """Получает официальный курс USD/KZT из RSS-ленты Нацбанка РК."""
    url = "https://nationalbank.kz" + "/rss/rates_all.xml"
    try:
        response = requests.get(url, timeout=8)
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            for item in root.findall('.//item'):
                title = item.find('title')
                description = item.find('description')
                if title is not None and title.text == 'USD' and description is not None:
                    return Decimal(description.text.strip())
    except Exception as e:
        print(f"[NBK Error] Ошибка получения курса USD/KZT: {e}")
    return Decimal('500.00')


def get_usd_kzt_rate():
    """Получает официальный курс USD/KZT из RSS-ленты Нацбанка РК."""
    url = "https://nationalbank.kz" + "/rss/rates_all.xml"
    try:
        response = requests.get(url, timeout=8)
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            for item in root.findall('.//item'):
                title = item.find('title')
                description = item.find('description')
                if title is not None and title.text == 'USD' and description is not None:
                    return Decimal(description.text.strip())
    except Exception as e:
        print(f"[NBK Error] Ошибка получения курса USD/KZT: {e}")
    return Decimal('500.00')


