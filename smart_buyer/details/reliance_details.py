# smart_buyer/details/reliance_details.py
"""
Reliance Digital details extractor - Original code unchanged
"""

import time
from playwright.sync_api import sync_playwright

def extract_reliance_specifications(page):
    """Reliance Digital specifications extractor"""
    specs = {}
    
    # Scroll to specifications
    page.wait_for_selector("#specification", timeout=30000)
    page.evaluate("document.querySelector('#specification').scrollIntoView()")
    time.sleep(2)

    sections = page.query_selector_all("#specification div[data-v-2e7e3602]")

    for section in sections:
        header = section.query_selector("div.specifications-header")
        if not header:
            continue

        section_name = header.inner_text().strip()

        rows = section.query_selector_all("li.specifications-list")
        for row in rows:
            try:
                key_el = row.query_selector("span")
                value_el = row.query_selector(".specifications-list--right ul")

                if key_el and value_el:
                    key = key_el.inner_text().strip()
                    value = value_el.inner_text().strip()
                    specs[f"{section_name} - {key}"] = value
            except:
                continue

    return specs

def extract_reliance_reviews(page, limit=5):
    """Reliance Digital reviews extractor"""
    reviews = []

    # Scroll to review section
    page.wait_for_selector("#review", timeout=30000)
    page.evaluate("document.querySelector('#review').scrollIntoView()")
    time.sleep(3)

    # Wait for RD widget to load
    page.wait_for_selector(
        "div.rd-feedback-service-review-container", timeout=30000
    )

    review_cards = page.query_selector_all(
        "div.rd-feedback-service-review-container"
    )

    for card in review_cards[:limit]:
        try:
            name_el = card.query_selector(
                ".rd-feedback-service-jds-desk-body-s"
            )
            location_el = card.query_selector(
                ".rd-feedback-service-jds-desk-body-xxs"
            )
            rating_el = card.query_selector(
                ".rd-feedback-service-rating-container"
            )
            date_el = card.query_selector(
                ".rd-feedback-service-review-row-top-right"
            )
            comment_el = card.query_selector(
                ".rd-feedback-service-review-row-bottom"
            )

            reviews.append({
                "reviewer": name_el.inner_text().strip() if name_el else "Anonymous",
                "location": location_el.inner_text().strip() if location_el else "N/A",
                "rating": rating_el.inner_text().strip() if rating_el else "N/A",
                "date": date_el.inner_text().strip() if date_el else "N/A",
                "text": comment_el.inner_text().strip() if comment_el else "N/A"
            })

        except Exception:
            continue

    return reviews
