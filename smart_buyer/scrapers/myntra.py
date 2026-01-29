# smart_buyer/scrapers/myntra.py
"""
Myntra scraper - Original code unchanged
"""

import re
from playwright.sync_api import sync_playwright

def clean_num(text):
    """From Myntra scraper"""
    return int(re.sub(r"[^\d]", "", text)) if text else "N/A"

def myntra_top_5(search_query):
    products_data = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
        )

        search_url = f"https://www.myntra.com/{search_query.replace(' ', '-')}"
        page.goto(search_url, timeout=60000)
        page.wait_for_timeout(5000)

        page.mouse.wheel(0, 3000)
        page.wait_for_timeout(3000)

        products = page.query_selector_all("li.product-base")
        products = products[:5]

        for product in products:
            try:
                brand = product.query_selector("h3.product-brand").inner_text()
                title = product.query_selector("h4.product-product").inner_text()

                price_el = product.query_selector(
                    "span.product-discountedPrice, span.product-price"
                )
                price = clean_num(price_el.inner_text()) if price_el else "N/A"

                rating_el = product.query_selector("span.product-ratingsContainer")
                rating = rating_el.inner_text() if rating_el else "N/A"

                reviews_el = product.query_selector("span.product-ratingCount")
                reviews = clean_num(reviews_el.inner_text()) if reviews_el else "N/A"

                link = product.query_selector("a").get_attribute("href")
                url = "https://www.myntra.com/" + link

                img = product.query_selector("img").get_attribute("src")

                products_data.append({
                    "name": f"{brand} {title}",
                    "price": f"₹{price}" if price != "N/A" else "N/A",
                    "rating": rating,
                    "ratings_count": reviews,
                    "image_url": img,
                    "product_url": url,
                    "source": "myntra"
                })

            except:
                continue

        browser.close()

    return products_data
