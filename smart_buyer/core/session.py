# smart_buyer/core/session.py
"""
Session state initialization
"""

import streamlit as st
from datetime import datetime

def init_session_state():
    """Initialize all session state variables"""
    defaults = {
        'page': 'search',
        'products': [],
        'top_products': [],
        'selected_product': None,
        'search_query': '',
        'scraping_in_progress': False,
        'scraping_done': False,
        'product_details_loaded': False,
        'price_history_loaded': False,
        'youtube_reviews_loaded': False,
        'show_add_to_cart_modal': False,
        'cart_to_add_to': None,
        'temp_carts': [],
        'show_assistant_modal': False,
        'assistant_product': None,
        'last_assistant_response': None,
        'assistant_history': []
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
