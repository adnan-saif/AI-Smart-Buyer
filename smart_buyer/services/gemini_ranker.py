# smart_buyer/services/gemini_ranker.py
"""
Gemini AI ranking service
"""

import json
import re
import google.generativeai as genai
from ..config.settings import GEMINI_API_KEY

# Initialize Gemini
genai.configure(api_key=GEMINI_API_KEY)
gemini_model = genai.GenerativeModel('gemini-2.5-flash')

def gemini_rank_products(products, search_query):
    """Use Gemini AI to rank products and return top 10"""
    if len(products) == 0:
        return []
    
    if len(products) <= 10:
        return products
    
    # Prepare data for Gemini
    cleaned_products = []
    for p in products:
        cleaned = {
            "name": p.get("name", "N/A"),
            "price": p.get("price", "N/A"),
            "rating": p.get("rating", "N/A"),
            "ratings_count": p.get("ratings_count", "N/A"),
            "source": p.get("source", "N/A")
        }
        cleaned_products.append(cleaned)
    
    # Create prompt for Gemini
    prompt = f"""
    You are a smart shopping assistant.

    User search query:
    "{search_query}"

    IMPORTANT RULES:
    - Use ONLY the products provided below
    - DO NOT invent or assume any new product
    - DO NOT change product names
    - If the user mentions a price limit (e.g. "under 50000"), 
    ONLY prefer products within that price range
    - If the user mentions a specific product or model 
    (e.g. "Apple MacBook M1"), prioritize showing that SAME product
    from multiple stores (Amazon, Flipkart, Croma, etc.)
    - Ignore unrelated products
    - Order products from MOST relevant to LEAST relevant

    Products list:
    {json.dumps(cleaned_products, indent=2)}

    TASK:
    Return ONLY a JSON array of indices (0-based) representing
    the correct ordered list of products based on user intent.

    Examples:
    User: "Laptop under 50000"
    Output: [3, 1, 7, 5]

    User: "Apple MacBook M1"
    Output: [4, 9, 2]

    FORMAT:
    Return ONLY a Python list like:
    [0, 4, 6]
    """

    try:
        response = gemini_model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Extract JSON array from response
        import ast
        if "[" in response_text and "]" in response_text:
            json_str = response_text[response_text.find("["):response_text.rfind("]")+1]
            top_indices = ast.literal_eval(json_str)
            
            # Get top products based on indices
            top_products = []
            for idx in top_indices[:10]:
                if idx < len(products):
                    top_products.append(products[idx])
            
            return top_products[:10]
        else:
            # Fallback sorting
            def product_score(p):
                rating = p.get("rating", "0")
                try:
                    rating_val = float(rating) if rating != "N/A" else 0
                except:
                    rating_val = 0
                
                price = p.get("price", "0")
                price_num = 0
                if price != "N/A":
                    nums = re.findall(r'\d+', price.replace(',', ''))
                    if nums:
                        try:
                            price_num = float(nums[0])
                        except:
                            price_num = 0
                
                # Higher rating, lower price is better
                return (rating_val, -price_num)
            
            return sorted(products, key=product_score, reverse=True)[:10]
    
    except Exception as e:
        # Simple fallback
        return products[:10]
