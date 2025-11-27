#!/usr/bin/env python3 
#   If needed run
#       sudo apt install python3-pip
#       pip3 install requests beautifulsoup4

import requests
from dataclasses import dataclass
from dataclasses import dataclass
from bs4 import BeautifulSoup
from pathlib import Path
import sys

@dataclass
class Stock:
    ticker: str
    company_name: str
    price: str
from pathlib import Path
import sys

@dataclass
class Stock:
    ticker: str
    company_name: str
    price: str

def scraper():
    URL = "https://finance.yahoo.com/markets/world-indices/"
    headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/51.0.2704.103 Safari/537.36', 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'}
    # page = requests.get(URL, headers=headers)
    soup = BeautifulSoup(page.content, "html.parser")
    stock_data_array: Stock = []
    for table_row in soup.find_all("tr"):
        ticker = table_row.find("span", class_="symbol")
        company_name = table_row.find("div", title=True)
        price = table_row.find("fin-streamer")        

        if not ticker or not company_name or not price:
            continue

        ticker_text = ticker.get_text().strip("^").strip()
        company_name_text = company_name.get("title").strip()
        price_text = price.get_text().strip()
        stock_data_array.append(Stock(ticker_text, company_name_text, price_text))
    return stock_data_array
    
if __name__ == "__main__":
    Path(".finance").mkdir(exist_ok=True)

    stock_data = scraper()
    for stock in stock_data:
        print(f"Stock data: {stock.ticker} {stock.company_name} ${stock.price}")