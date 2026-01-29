# smart_buyer/details/amazon_details.py
"""
Amazon details extractor - Original code unchanged
"""

import streamlit as st
from playwright.sync_api import sync_playwright

def extract_specs_and_reviews_playwright(page, product_url):
    """EXACTLY from your original Amazon code"""
    st.info("Opening product page...")
    page.goto(product_url, timeout=60000)
    page.wait_for_timeout(4000)

    details = {
        "specifications": {},
        "reviews": []
    }

    page.mouse.wheel(0, 3500)
    page.wait_for_timeout(3000)

    # -------------------------
    # SPECIFICATIONS
    # -------------------------
    spec_tables = [
        "#productDetails_techSpec_section_1",
        "#technicalSpecifications_section_1",
        "#productDetails_detailBullets_sections1",
        "#prodDetails"
    ]

    for table_selector in spec_tables:
        table = page.query_selector(table_selector)
        if table:
            rows = table.query_selector_all("tr")
            for row in rows:
                th = row.query_selector("th")
                td = row.query_selector("td")
                if th and td:
                    details["specifications"][th.inner_text().strip()] = td.inner_text().strip()

    if not details["specifications"]:
        bullets = page.query_selector_all("#detailBullets_feature_div li")
        for li in bullets:
            spans = li.query_selector_all("span")
            if len(spans) >= 2:
                key = spans[0].inner_text().replace(":", "").strip()
                value = spans[1].inner_text().strip()
                details["specifications"][key] = value

    # Reviews
    review_blocks = page.query_selector_all("li[data-hook='review']")

    for review in review_blocks[:5]:
        review_data = {}

        # Reviewer
        user_el = review.query_selector("span.a-profile-name")
        if user_el:
            review_data["reviewer"] = user_el.inner_text().strip()

        # Rating
        rating_el = review.query_selector(
            "i[data-hook='review-star-rating'] span.a-icon-alt"
        )
        if rating_el:
            review_data["rating"] = rating_el.inner_text().strip()

        # Review text
        text_el = (
            review.query_selector("div[data-reviewbind='ReviewText']")
            or review.query_selector("span[data-hook='review-body']")
        )
        if text_el:
            review_data["text"] = text_el.inner_text().strip()

        # Date
        date_el = review.query_selector("span[data-hook='review-date']")
        if date_el:
            review_data["date"] = date_el.inner_text().strip()

        details["reviews"].append(review_data)

    return details
