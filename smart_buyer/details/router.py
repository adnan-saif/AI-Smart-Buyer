# smart_buyer/details/router.py
"""
Unified detail extractor router
"""

import streamlit as st
import time
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

from .amazon_details import extract_specs_and_reviews_playwright
from .flipkart_details import extract_product_details
from .myntra_details import myntra_product_details
from .croma_details import extract_croma_specifications, extract_croma_reviews
from .reliance_details import extract_reliance_specifications, extract_reliance_reviews
from ..core.threading_utils import run_in_thread

def get_product_details(product_url: str, source: str):
    """Route to appropriate detail extractor based on source"""
    details = {
        "specifications": {},
        "reviews": []
    }
    
    if "amazon" in source:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120 Safari/537.36"
                )
            )
            details = extract_specs_and_reviews_playwright(page, product_url)
            browser.close()
    
    elif "flipkart" in source:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            page.goto(product_url, timeout=60000)
            time.sleep(3)
            details = extract_product_details(page)
            browser.close()
            # Convert Flipkart format to standard format
            standardized = {
                "specifications": details.get("specifications", {}),
                "reviews": []
            }
            
            if "highlights" in details:
                for i, highlight in enumerate(details["highlights"], 1):
                    standardized["specifications"][f"Highlight {i}"] = highlight
            
            if "reviews" in details:
                for review in details["reviews"]:
                    standardized["reviews"].append({
                        "reviewer": "Flipkart Customer",
                        "rating": review.get("rating", "N/A"),
                        "text": review.get("text", review.get("summary", "N/A"))
                    })
            
            return standardized
    
    elif "myntra" in source:
        details = myntra_product_details(product_url)
    
    elif "croma" in source:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            page.goto(product_url, timeout=60000)
            time.sleep(3)
            
            details["specifications"] = extract_croma_specifications(page)
            details["reviews"] = extract_croma_reviews(page)
            browser.close()
    
    elif "reliance" in source or "reliancedigital" in source:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            page.goto(product_url, timeout=60000)
            time.sleep(3)
            
            details["specifications"] = extract_reliance_specifications(page)
            details["reviews"] = extract_reliance_reviews(page)
            browser.close()
    
    else:
        details["specifications"] = {"Note": f"Detailed specs not implemented for {source}"}
        details["reviews"] = []
    
    return details
