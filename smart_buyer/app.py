# smart_buyer/app.py
"""
🚀 Streamlit entry point (ONLY UI routing)
"""

import streamlit as st
import sys
import asyncio
from datetime import datetime

# Set Windows event loop policy FIRST (critical for Playwright)
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from .core.session import init_session_state
from .ui.sidebar import show_sidebar
from .ui.search_page import search_page
from .ui.product_page import product_page
from .ui.carts_page import carts_page
from .ui.assistant_page import assistant_page

def main():
    """Main Streamlit app"""

    # Add custom CSS
    with open("smart_buyer/ui/custom.css",encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

    # Configure page
    st.set_page_config(
        page_title="Smart Buyer - AI Shopping Assistant",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    init_session_state()
    
    # Show sidebar
    show_sidebar()
    
    # Main content area based on current page
    if st.session_state.page == "search":
        search_page()
    elif st.session_state.page == "product":
        product_page()
    elif st.session_state.page == "carts":
        carts_page()
    elif st.session_state.page == "assistant":
        assistant_page()
    
    # Footer
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col2:
        st.caption("Built with Streamlit & Playwright")
    with col1:
        st.caption("Developed by OpenAI Engineer")
    with col3:
        st.caption("© 2024 Smart Buyer")

if __name__ == "__main__":    
    main()
