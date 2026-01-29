# smart_buyer/details/croma_details.py
"""
Croma details extractor - Original code unchanged
"""

import time
from playwright.sync_api import sync_playwright

def extract_croma_specifications(page):
    """Croma specifications extractor"""
    specs = {}
    
    # Scroll to load specs
    page.evaluate("window.scrollBy(0, 2000)")
    time.sleep(2)

    # Expand Specifications accordion if present
    spec_header = page.query_selector("h2:has-text('Specifications')")
    if spec_header:
        spec_header.click()
        time.sleep(2)

    spec_container = page.query_selector("#specification_container")

    if spec_container:
        categories = spec_container.query_selector_all("ul.cp-specification-info")

        for cat in categories:
            title_el = cat.query_selector("h3.title")
            category = title_el.inner_text().strip() if title_el else "General"
            
            rows = cat.query_selector_all("ul.cp-specification-spec-info div")
            for row in rows:
                key_el = row.query_selector("h4")
                val_el = row.query_selector(".cp-specification-spec-details")
                if key_el and val_el:
                    key = key_el.inner_text().strip()
                    value = val_el.inner_text().strip()
                    specs[f"{category} - {key}"] = value
    
    return specs

def extract_croma_reviews(page):
    """Croma reviews extractor"""
    reviews = []
    
    page.evaluate("window.scrollBy(0, 3500)")
    time.sleep(3)

    review_cards = page.query_selector_all("div[class*='review']")

    real_reviews = []

    for r in review_cards:
        text = r.inner_text().strip().lower()
        if (
            len(text) > 60
            and "overall rating" not in text
            and "write a review" not in text
        ):
            real_reviews.append(r)

    if real_reviews:
        for i, review in enumerate(real_reviews[:5], start=1):
            title = review.query_selector("h3")
            content = review.query_selector("p")
            rating = review.query_selector("span")

            reviews.append({
                "reviewer": f"Reviewer {i}",
                "rating": rating.inner_text().strip() if rating else "N/A",
                "summary": title.inner_text().strip() if title else "N/A",
                "text": content.inner_text().strip() if content else "N/A"
            })
    
    return reviews
