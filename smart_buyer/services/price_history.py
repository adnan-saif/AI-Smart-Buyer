# smart_buyer/services/price_history.py
"""
Price history service - Original code unchanged
"""

import requests
from bs4 import BeautifulSoup

def get_price_info(url):
    """Simple price info extractor - Modified for Streamlit"""
    try:
        # Search product
        search = requests.post("https://pricehistory.app/api/search", 
                             json={"url": url},
                             headers={'Content-Type': 'application/json'}).json()
        
        if not search.get("status"): 
            return {"error": search.get('message')}
        
        # Get price page
        price_url = f"https://pricehistory.app/p/{search['code']}"
        html = requests.get(price_url).text
        soup = BeautifulSoup(html, 'html.parser')
        
        result = {
            "title": None,
            "current_price": None,
            "mrp": None,
            "discount": None,
            "lowest_price": None,
            "average_price": None,
            "highest_price": None,
            "price_drops": [],
            "price_url": price_url,
            "success": True
        }
        
        # Product title
        title = soup.find('h1')
        if title:
            result["title"] = title.text.strip()[:100]
        
        # Current price
        price = soup.find('div', class_='ph-pricing-pricing')
        mrp = soup.find('div', class_='ph-pricing-mrp')
        disc = soup.find('div', class_='ph-pricing-discount')
        
        result["current_price"] = price.text.strip() if price else 'N/A'
        result["mrp"] = mrp.text.strip() if mrp else 'N/A'
        result["discount"] = disc.text.strip() if disc else 'N/A'
        
        # Historical prices
        def get_price_value(cls):
            div = soup.find('div', class_=cls)
            if div:
                amount = div.find('span', class_='amount')
                if amount:
                    return amount.text.strip()
            return 'N/A'
        
        result["lowest_price"] = get_price_value('text-info')
        result["average_price"] = get_price_value('text-warning')
        result["highest_price"] = get_price_value('text-danger')
        
        # ALL Price drops
        drops = soup.find_all('div', class_='price-drop-item')
        
        if drops:
            for i, drop in enumerate(drops, 1):
                drop_info = {}
                
                # Date
                date = drop.find('span', class_='text-muted')
                if date:
                    drop_info["date"] = date.text.strip()
                
                # Prices
                prices = drop.find_all('span', class_='h5')
                if len(prices) >= 2:
                    drop_info["old_price"] = prices[0].text.strip()
                    drop_info["new_price"] = prices[2].text.strip() if len(prices) > 2 else prices[1].text.strip()
                
                # Percentage
                percent = drop.find('span', class_='badge-pill')
                if percent:
                    drop_info["drop_percent"] = percent.text.strip()
                
                result["price_drops"].append(drop_info)
        
        return result
        
    except Exception as e:
        return {"error": str(e), "success": False}
