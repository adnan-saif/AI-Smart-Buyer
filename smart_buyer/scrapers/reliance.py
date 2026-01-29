# smart_buyer/scrapers/reliance.py
"""
Reliance Digital scraper - Original code unchanged
"""

import re
import time
import urllib.parse
from playwright.sync_api import sync_playwright

def scrape_reliance_digital(search_query):
    q = urllib.parse.quote(search_query)
    url = f"https://www.reliancedigital.in/products?q={q}"

    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        page.goto(url, timeout=60000)
        page.wait_for_selector("a[href^='/product/']", timeout=20000)
        time.sleep(2)

        product_links = page.query_selector_all("a[href^='/product/']")
        seen = set()

        for link in product_links:
            if len(results) == 5:
                break

            href = link.get_attribute("href")
            if not href or href in seen:
                continue
            seen.add(href)

            try:
                card = link.evaluate_handle(
                    "el => el.closest('li') || el.closest('div')"
                )

                img = card.query_selector("img")
                name = (
                    img.get_attribute("alt").strip()
                    if img and img.get_attribute("alt")
                    else "N/A"
                )

                image_url = (
                    img.get_attribute("data-src")
                    or img.get_attribute("src")
                    if img else "N/A"
                )

                text = card.inner_text()

                price_match = re.search(r"₹[\d,]+(?:\.\d+)?", text)
                price = price_match.group() if price_match else "N/A"

                rating_match = re.search(r"\b([1-5](?:\.\d)?)\s*★", text)
                rating = rating_match.group(1) if rating_match else "N/A"

                review_match = re.search(r"\((\d+)\)", text)
                reviews = review_match.group(1) if review_match else "N/A"

                product_url = "https://www.reliancedigital.in" + href

                results.append({
                    "name": name,
                    "price": price,
                    "rating": rating,
                    "ratings_count": reviews,
                    "image_url": image_url,
                    "product_url": product_url,
                    "source": "reliance_digital"
                })

            except Exception as e:
                print("Error parsing product:", e)

        browser.close()

    return results
