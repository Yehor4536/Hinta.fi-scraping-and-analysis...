import pandas as pd
import time
import random
from bs4 import BeautifulSoup
from curl_cffi import requests 
from playwright.sync_api import sync_playwright
import os 

print("Step 1")

data = []

with sync_playwright() as p: 
    browser = p.chromium.connect_over_cdp("http://localhost:9222")
    context = browser.contexts[0]
    page = browser.contexts[0].pages[0]

    page.goto("https://hinta.fi/haku?q=puhelimet&l=1", wait_until="domcontentloaded")

    for page_n in range(1, 81): 
        url = f"https://hinta.fi/haku?q=puhelimet&l=1&p={page_n}"
        page.goto(url, wait_until="domcontentloaded")

        time.sleep(random.uniform(2.0, 4.5))
        html = page.content()
        
        soup = BeautifulSoup(html, "html.parser")

        cards = soup.find_all("tr", class_="hv-prt-tr")
        if not cards: 
            print(f"No cards left; Page: {page_n} ...")
            break

        for card in cards: 
            link_tag = card.find("a", class_="hv-button")
            link = "https://hinta.fi" + link_tag.get("href") if (link_tag and link_tag.get("href")) else None

            name_tag = card.find("strong", class_="hv--name")
            name = name_tag.get_text(strip=True) if name_tag else None

            group_tag = card.find("div", class_="hv--group")
            group = group_tag.get_text(strip=True) if group_tag else None

            features_tag = card.find("div", class_="hv--features")
            features = features_tag.get_text(strip=True) if features_tag else None

            price = card.get("data-price")
            total_price = card.get("data-price-total")

            availability_tag = card.find("span", class_="hv-visual-hide")
            availability = availability_tag.get_text(strip=True) if availability_tag else None

            store_count_tag = card.find("td", class_="hv-prt-td hv--store-count")     
            store_count = store_count_tag.get_text(strip=True) if store_count_tag else None

            data.append({
                "name": name, 
                "link": link, 
                "group": group, 
                "features": features, 
                "price": price, 
                "delivery": total_price, 
                "availability": availability, 
                "store_count": store_count
            })

        print(f"Page: {page_n} ; Data scraped: {len(data)}")

        df = pd.DataFrame(data)
        time.sleep(random.uniform(0.1, 1.2))
        df.to_csv("hintaFI.csv", index=False, encoding="utf-8-sig")

    browser.close()
    print("Done")

print("Step 2")

print(df.head(100))
print(df.duplicated().sum())
print(df.isna().sum())

print("Step 3")

check = pd.read_csv("hintaFI.csv")
csv_path = os.path.abspath("hintaFI.csv")
print("File: ", os.path.exists(csv_path))

print("------------------------------------")