# smart_buyer/scrapers/amazon.py
"""
Amazon scraper - Original code unchanged
"""

import streamlit as st
import re
from urllib.parse import quote_plus
from playwright.sync_api import sync_playwright

def clean_number(text):
    """From Amazon scraper"""
    if not text:
        return "N/A"
    nums = re.findall(r"[\d,]+", text)
    return nums[0] if nums else "N/A"

def scrape_amazon_top5(query):
    url = f"https://www.amazon.in/s?k={quote_plus(query)}"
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

        st.info("Opening Amazon...")
        page.goto(url, timeout=60000)
        page.wait_for_timeout(4000)

        cards = page.query_selector_all(
            "div[data-component-type='s-search-result']"
        )

        for card in cards:
            if len(results) == 5:
                break

            try:
                name_el = card.query_selector(
                    "div[data-cy='title-recipe'] h2 span"
                )
                name = name_el.inner_text().strip() if name_el else "N/A"

                # FIX: Get correct product link
                link_el = None
                # Try to find product link with /dp/ or /gp/product/
                all_links = card.query_selector_all("a")
                for link in all_links:
                    href = link.get_attribute("href") or ""
                    if ("/dp/" in href or "/gp/product/" in href) and "slredirect" not in href:
                        link_el = link
                        break
                
                # If not found, use the original selector
                if not link_el:
                    link_el = card.query_selector("div[data-cy='title-recipe'] a")
                
                product_url = None
                if link_el:
                    href = link_el.get_attribute("href") or ""
                    if href:
                        # Clean and format URL
                        if href.startswith("/"):
                            product_url = "https://www.amazon.in" + href.split("?")[0]
                        elif "amazon.in" in href:
                            # Extract clean URL (remove ref, tag parameters)
                            base_url = href.split("?")[0]
                            product_url = base_url
                        else:
                            product_url = "https://www.amazon.in" + href.split("?")[0]
                
                # Skip if URL is invalid
                if not product_url or "javascript:" in product_url.lower():
                    continue

                img_el = card.query_selector("img")
                image_url = img_el.get_attribute("src") if img_el else "N/A"

                price_el = card.query_selector("span.a-price > span.a-offscreen")
                price = price_el.inner_text().strip() if price_el else "N/A"

                rating_el = card.query_selector("span.a-icon-alt")
                rating = rating_el.inner_text().split()[0] if rating_el else "N/A"

                ratings_count = "N/A"
                rating_link = card.query_selector(
                    "a[aria-label*='ratings'] span"
                )
                if rating_link:
                    ratings_count = clean_number(
                        rating_link.inner_text()
                    )

                results.append({
                    "name": name,
                    "price": price,
                    "rating": rating,
                    "ratings_count": ratings_count,
                    "image_url": image_url,
                    "product_url": product_url,
                    "source": "amazon"
                })

            except:
                continue

        browser.close()

    return results
