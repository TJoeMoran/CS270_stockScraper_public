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
    # for stock in stock_data:
    #     print(f"Stock data: {stock.ticker} {stock.company_name} ${stock.price}")

    sys.argv = ["./stock.py", "gspc", "dji", "rut", "hsi", "fchi"]

    for arg in sys.argv[1:]:
        arg = arg.upper()
        for stock in stock_data:
            if arg == stock.ticker:
                print(stock.company_name)
                print(f"The current price is ${stock.price}")
                current_files = Path(".finance").iterdir()
                for file in current_files:
                    if file.name.startswith(arg):
                        old_file = open(file, mode='r')
                        old_price = old_file.readline().strip()
                        old_file.close()
                        print(f"The old price was ${old_price}")
                        old_price_num = float(old_price.replace(",", ""))
                        cur_price_num = float(stock.price.replace(",", ""))
                        price_diff = cur_price_num - old_price_num
                        file_info = file.stat()
                        date_time = datetime.fromtimestamp(file_info.st_mtime)
                        file_mod_date = date_time.date()
                        file_mod_time = date_time.time().replace(microsecond=0)
                        print(f"Price changed by ${price_diff:.2f} since your last check on {file_mod_date} {file_mod_time}\n")
                        old_path = Path(f".finance/{file.name}")
                        old_path.unlink()
                new_name = arg+"_"+str(datetime.now().date())+"_"+str(datetime.now().time().replace(microsecond=0))
                new_file = open(f".finance/{new_name}", mode='w+')
                new_file.write(stock.price)
                new_file.close()