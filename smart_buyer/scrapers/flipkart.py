# smart_buyer/scrapers/flipkart.py
"""
Flipkart scraper - Original code unchanged
"""

import streamlit as st
import re
import time
from urllib.parse import quote_plus
from playwright.sync_api import sync_playwright

def extract_numbers(text):
    """From Flipkart scraper"""
    return re.findall(r"\d+", text)

def scrape_flipkart_top5(query):
    url = f"https://www.flipkart.com/search?q={quote_plus(query)}"
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120 Safari/537.36"
            )
        )

        st.info("Opening Flipkart...")
        page.goto(url, timeout=60000)

        try:
            page.locator("button:has-text('✕')").click(timeout=5000)
        except:
            pass

        page.wait_for_selector("a.k7wcnx", timeout=30000)
        time.sleep(2)

        product_links = page.query_selector_all("a.k7wcnx")

        for link in product_links:
            if len(results) == 5:
                break

            try:
                card = link.evaluate_handle("el => el.closest('div[data-id]')")

                product_url = link.get_attribute("href")
                if product_url and not product_url.startswith("http"):
                    product_url = "https://www.flipkart.com" + product_url

                img = card.query_selector("img")
                image_url = img.get_attribute("src") if img else "N/A"
                name = img.get_attribute("alt") if img else "N/A"

                price = "N/A"
                price_el = (
                    card.query_selector("div.hZ3P6w")
                    or card.query_selector("div.h23Pbw")
                )
                if price_el:
                    price = price_el.inner_text().strip()

                rating = "N/A"
                rating_el = card.query_selector("span.CjyrHS div.MKiFS6")
                if rating_el:
                    rating = rating_el.inner_text().strip().split()[0]

                ratings_count = "0"
                reviews_count = "0"
                rr_el = card.query_selector("span.PvbNMB")
                if rr_el:
                    nums = extract_numbers(rr_el.inner_text())
                    if len(nums) >= 1:
                        ratings_count = nums[0]
                    if len(nums) >= 2:
                        reviews_count = nums[1]

                results.append({
                    "name": name,
                    "price": price,
                    "rating": rating,
                    "ratings_count": ratings_count,
                    "reviews": reviews_count,
                    "image_url": image_url,
                    "product_url": product_url,
                    "source": "flipkart"
                })

            except:
                continue

        browser.close()

    return results
