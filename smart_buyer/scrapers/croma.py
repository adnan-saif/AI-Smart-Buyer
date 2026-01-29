# smart_buyer/scrapers/croma.py
"""
Croma scraper - Original code unchanged
"""

import time
import urllib.parse
from playwright.sync_api import sync_playwright

def build_croma_search_url(query):
    encoded = urllib.parse.quote(query)
    return f"https://www.croma.com/searchB?q={encoded}%3Arelevance&text={encoded}"

def scrape_croma_top5(query):
    SEARCH_URL = build_croma_search_url(query)
    products = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(SEARCH_URL, timeout=60000)

        page.wait_for_selector("li.product-item", timeout=60000)
        time.sleep(3)

        cards = page.query_selector_all("li.product-item")

        for i, card in enumerate(cards, start=1):
            if i > 5:
                break

            try:
                name_el = card.query_selector("h3")
                name = name_el.inner_text().strip() if name_el else "N/A"

                price_el = card.query_selector("span.amount")
                price = price_el.inner_text().strip() if price_el else "N/A"

                rating = "N/A"
                reviews = "N/A"

                rating_el = card.query_selector("span.rating-text")
                if rating_el:
                    rating = rating_el.inner_text().strip()
                    review_el = card.query_selector("span.rating-text + span span")
                    if review_el:
                        reviews = review_el.inner_text().strip()

                link_el = card.query_selector("a[href]")
                product_url = (
                    "https://www.croma.com" + link_el.get_attribute("href")
                    if link_el else "N/A"
                )

                img_el = card.query_selector("img")
                image_url = (
                    img_el.get_attribute("data-src") or img_el.get_attribute("src")
                    if img_el else "N/A"
                )

                products.append({
                    "name": name,
                    "price": price,
                    "rating": rating.split()[0] if rating != "N/A" else "N/A",
                    "ratings_count": reviews,
                    "image_url": image_url,
                    "product_url": product_url,
                    "source": "croma"
                })

            except:
                continue

        browser.close()

    return products
