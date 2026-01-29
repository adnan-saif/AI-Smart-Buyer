# smart_buyer/services/buy_assistant.py
"""
Buy Assistant service
"""

import google.generativeai as genai
from ..config.settings import GEMINI_API_KEY

# Initialize Gemini
genai.configure(api_key=GEMINI_API_KEY)
gemini_model = genai.GenerativeModel('gemini-2.5-flash')

class BuyAssistant:
    """Personalized shopping assistant with cart access"""
    
    @staticmethod
    def ask_assistant(question: str, cart_data=None):
        """
        Ask the assistant a question with cart context
        """
        context = ""
        if cart_data:
            cart_summary = []
            for cart in cart_data:
                cart_info = f"Cart '{cart['name']}':\n"
                for i, product in enumerate(cart.get('products', []), 1):
                    cart_info += f"  {i}. {product.get('name', 'Unknown')} - {product.get('price', 'N/A')} ({product.get('source', 'Unknown')})\n"
                cart_summary.append(cart_info)
            
            context = f"\nUser's Carts:\n{''.join(cart_summary)}\n"
        
        prompt = f"""
        You are a personalized shopping assistant. The user is asking: "{question}"
        
        {context if context else "The user doesn't have any items in their carts yet."}
        
        Provide helpful, personalized advice considering:
        1. Value for money
        2. User's existing cart items
        3. Product quality and reliability
        4. Brand reputation
        5. Any specific needs mentioned
        
        Be concise but thorough. If comparing products, highlight pros and cons.
        """
        
        try:
            response = gemini_model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Sorry, I couldn't process your request. Error: {e}"
