# smart_buyer/details/flipkart_details.py
"""
Flipkart details extractor - Original code unchanged
"""

from bs4 import BeautifulSoup
import time
from playwright.sync_api import sync_playwright

def extract_product_details(page):
    """EXACTLY from your original Flipkart code"""
    soup = BeautifulSoup(page.content(), "html.parser")

    data = {}

    # BASIC INFO
    data["basic_info"] = {}
    name = soup.find("span", class_="LMizgS")
    if name:
        data["basic_info"]["name"] = name.get_text(strip=True)

    price = soup.find("div", class_="hZ3P6w")
    if price:
        data["basic_info"]["price"] = price.get_text(strip=True)

    rating = soup.find("div", class_="MKiFS6")
    if rating:
        data["basic_info"]["rating"] = rating.get_text(strip=True)

    rating_count = soup.find("span", class_="PvbNMB")
    if rating_count:
        data["basic_info"]["rating_count"] = rating_count.get_text(strip=True)

    # HIGHLIGHTS
    highlights = []
    highlight_box = soup.find("div", class_="jwbTM1")
    if highlight_box:
        for li in highlight_box.find_all("li"):
            highlights.append(li.get_text(strip=True))
    data["highlights"] = highlights

    # SPECIFICATIONS
    specs = {}
    sections = soup.find_all("div", class_="QZKsWF")
    for section in sections:
        title = section.find("div", class_="ZRVDNa")
        if not title:
            continue
        section_name = title.get_text(strip=True)
        
        table = section.find("table", class_="n7infM")
        if not table:
            continue

        for row in table.find_all("tr"):
            label = row.find("td", class_="JMeybS")
            value = row.find("td", class_="QPlg21")
            if label and value:
                key = label.get_text(strip=True)
                val = value.get_text(" ", strip=True)
                
                # Add section name as prefix for grouping
                specs[f"{section_name} - {key}"] = val

    data["specifications"] = specs

    # REVIEWS
    reviews = []
    review_blocks = soup.find_all("div", class_="mlW33x")[:5]
    for block in review_blocks:
        review = {}

        r = block.find("div", class_="MKiFS6")
        if r:
            review["rating"] = r.get_text(strip=True)

        s = block.find("p", class_="qW2QI1")
        if s:
            review["summary"] = s.get_text(strip=True)

        t = block.find("div", class_="G4PxIA")
        if t:
            review["text"] = t.get_text(" ", strip=True)

        reviews.append(review)

    data["reviews"] = reviews
    return data
