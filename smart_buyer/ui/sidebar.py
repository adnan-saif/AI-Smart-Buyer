# smart_buyer/ui/sidebar.py
"""
Sidebar component
"""

import streamlit as st
from datetime import datetime

def show_sidebar():
    """Render the sidebar navigation"""
    with st.sidebar:
        st.title("📠 Smart Buyer")
        st.markdown("---")
        
        # Navigation
        if st.button("🔍 Search Products", use_container_width=True, 
                    type="primary" if st.session_state.page == "search" else "secondary"):
            st.session_state.page = "search"
            st.rerun()
        
        if st.button("🛒 My Carts", use_container_width=True,
                    type="primary" if st.session_state.page == "carts" else "secondary"):
            st.session_state.page = "carts"
            st.rerun()
        
        if st.button("🤖 Buy Assistant", use_container_width=True,
                    type="primary" if st.session_state.page == "assistant" else "secondary"):
            st.session_state.page = "assistant"
            st.rerun()
        
        st.markdown("---")
        
        # Display cart summary
        from ..carts.cart_system import CartSystem
        cart_system = CartSystem()
        carts = cart_system.get_user_carts()
        if carts:
            st.subheader("🛒 Your Carts")
            total_items = sum(len(cart.get('products', [])) for cart in carts)
            st.write(f"**{len(carts)} cart(s)**")
            st.write(f"**{total_items} item(s)**")
        
        st.markdown("---")
        st.caption(f"Session: {datetime.now().strftime('%H:%M:%S')}")
