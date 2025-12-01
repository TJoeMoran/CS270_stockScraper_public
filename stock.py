#!/usr/bin/env python3 
"""
    Description: This program scrapes stock data from Yahoo Finance and compares with the
                 saved data from the last program run. 
    Author: Joseph Moran
    Date: 2025-11-03
"""

import requests
from dataclasses import dataclass
from bs4 import BeautifulSoup
from pathlib import Path
import sys
from datetime import datetime

@dataclass
class Stock:
    ticker: str
    company_name: str
    price: str

URL = "https://finance.yahoo.com/markets/world-indices/"
headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/51.0.2704.103 Safari/537.36', 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'}    

def scraper():
    """
    Description: Scrapes stock data from webpage using BeautifulSoup, extracts relevant data,
                 and stores it in a list of Stock classes
    Args: none
    Return: stock_data_array (Stock []): list of Stock classes
    """
    page = requests.get(URL, headers=headers)
    soup = BeautifulSoup(page.content, "html.parser")
    stock_data_array: list[Stock] = []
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

def getFile(directory, start_str):
    """
    Description: Searches a directory for a file starting with the given string
    Args: directory (Path): directory to be searched
          start_str (str): starting string
    Return: file (Path): file that starts with given string; or None if file is not found
    """
    for file in directory.iterdir():
        if file.name.startswith(start_str):
            return file
    return None

def getPrice(file):
    """
    Description: Reads a file containing a price
    Args: file (Path): file for reading
    Return: price (str): price read from file
    """
    f = open(file, mode='r')
    price = f.readline().strip()
    f.close()
    return price

def getPriceChange(old_price, new_price):
    """
    Description: Cleans and subtracts two price strings
    Args: old_price (str): old price
          new_price (str): new price
    Return: price_diff (float): difference between prices
    """
    old_price_clean = float(old_price.replace(",", ""))
    new_price_clean = float(new_price.replace(",", ""))
    price_diff = new_price_clean - old_price_clean
    return price_diff

def getTimeandDate(file):
    """
    Description: Gets modification time and date of a file
    Args: file (Path): file
    Return: file_mod_date (str): file modification date (YYYY-MM-DD)
            file_mod_time (str): file modification time (HR-MIN-SEC)
    """
    file_info = file.stat()
    date_time = datetime.fromtimestamp(file_info.st_mtime)
    file_mod_date = date_time.date()
    file_mod_time = date_time.time().replace(microsecond=0)
    return file_mod_date, file_mod_time
    
if __name__ == "__main__":
    financedir = Path(".finance")
    financedir.mkdir(exist_ok=True)

    stock_data = scraper()
    
    for arg in sys.argv[1:]:
        arg = arg.upper()
        for stock in stock_data:
            if arg == stock.ticker:
                print(stock.company_name)
                print(f"The current price is ${stock.price}")
                file = getFile(financedir, arg)
                if file is None:
                    print()
                else:
                    old_price = getPrice(file)
                    print(f"The old price was ${old_price}")
                    price_diff = getPriceChange(old_price, stock.price)
                    file_mod_date, file_mod_time = getTimeandDate(file)
                    if price_diff == 0:
                        print(f"Price has not changed since your last check on {file_mod_date} {file_mod_time}\n")
                    else:
                        dir_of_change = "decreased" if price_diff < 0 else "increased"
                        print(f"Price {dir_of_change} by ${price_diff:.2f} since your last check on {file_mod_date} {file_mod_time}\n")
                    old_path = Path(f".finance/{file.name}")
                    old_path.unlink()                   
                new_name = arg+"_"+str(datetime.now().date())+"_"+str(datetime.now().time().replace(microsecond=0))
                new_file = open(f".finance/{new_name}", mode='w+')
                new_file.write(stock.price)
                new_file.close()