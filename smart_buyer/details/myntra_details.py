# smart_buyer/details/myntra_details.py
"""
Myntra details extractor - Original code unchanged
"""

from playwright.sync_api import sync_playwright

def myntra_product_details(product_url):
    """EXACTLY from your original Myntra code"""
    details = {
        "specifications": {},
        "reviews": []
    }
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
        )

        page.goto(product_url, timeout=60000)
        page.wait_for_timeout(6000)

        # -------- PRODUCT DETAILS (FROM window.__myx) --------
        try:
            myx_data = page.evaluate("window.__myx")
            product_details = myx_data["pdpData"].get("productDetails", [])

            if product_details:
                for section in product_details:
                    sec_title = section.get("title", "Details")
                    desc = section.get("description", "")

                    desc = (
                        desc.replace("<br>", "\n")
                            .replace("<br/>", "\n")
                            .replace("<p>", "")
                            .replace("</p>", "")
                            .strip()
                    )

                    details["specifications"][sec_title] = desc

        except Exception as e:
            details["specifications"]["Error"] = f"Failed to extract product details: {e}"

        # -------- SPECIFICATIONS (FROM window.__myx) --------
        try:
            attributes = myx_data["pdpData"].get("articleAttributes", {})
            if attributes:
                for k, v in attributes.items():
                    details["specifications"][k] = v
        except:
            pass

        # -------- REVIEWS (FROM window.__myx) --------
        try:
            reviews_data = myx_data["pdpData"]["ratings"]["reviewInfo"]["topReviews"][:5]

            if reviews_data:
                for i, r in enumerate(reviews_data, 1):
                    author = r.get("userName", "Anonymous")
                    rating = r.get("userRating", "N/A")
                    text = r.get("reviewText", "N/A")
                    timestamp = r.get("timestamp")

                    date_str = "N/A"
                    if timestamp:
                        date_str = page.evaluate(
                            "(ts) => new Date(Number(ts)).toDateString()", timestamp
                        )

                    details["reviews"].append({
                        "reviewer": author,
                        "rating": rating,
                        "text": text,
                        "date": date_str
                    })

        except Exception as e:
            details["reviews"] = [{"error": f"Failed to extract reviews: {e}"}]

        browser.close()
    
    return details
