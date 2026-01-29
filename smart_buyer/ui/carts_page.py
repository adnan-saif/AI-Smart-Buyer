# smart_buyer/ui/carts_page.py
"""
Carts page UI
"""

import streamlit as st
import time
from ..carts.cart_system import CartSystem
from ..services.buy_assistant import BuyAssistant

def carts_page():
    """Carts management page"""
    st.title("🛒 My Carts")
    
    cart_system = CartSystem()
    carts = cart_system.get_user_carts()
    
    # Create new cart section
    with st.expander("➕ Create New Cart", expanded=False):
        new_cart_name = st.text_input("Cart Name:", placeholder="Enter cart name...")

        if st.button("Create", use_container_width=True):
            if new_cart_name.strip():
                cart_id = cart_system.create_cart(new_cart_name)
                if cart_id:
                    st.success(f"Created cart: '{new_cart_name}'")
                    st.rerun()
                else:
                    st.error("Failed to create cart")
            else:
                st.error("Please enter a cart name")
    
    if not carts:
        st.info("You don't have any carts yet.")
        st.markdown("Add products from search results to create your first cart!")
        
        if st.button("🔍 Go to Search"):
            st.session_state.page = "search"
            st.rerun()
        return
    
    # Display all carts
    for cart_idx, cart in enumerate(carts):
        with st.expander(f"📦 {cart['name']} ({len(cart.get('products', []))} items)", expanded=True):
            products = cart.get('products', [])
            
            if not products:
                st.info("This cart is empty")
            else:
                for i, product in enumerate(products, 1):
                    col_a, col_b, col_c = st.columns([1, 3, 1])
                    
                    with col_a:
                        if product.get('image_url') and product['image_url'] != 'N/A':
                            try:
                                st.image(product['image_url'], width=220)
                            except:
                                st.info("📷")
                        else:
                            st.info("📷")
                    
                    with col_b:
                        st.markdown(f"#### {product.get('name', 'Unknown')[:60]}")
                        st.write(f"##### **Price:** {product.get('price', 'N/A')}")
                        st.write(f"##### **Rating:** {product.get('rating', 'N/A')}")
                        st.caption(f"Source: {product.get('source', 'N/A').upper()}")
                    
                    with col_c:
                        # Remove button
                        if st.button("🗑️", key=f"remove_{cart['_id']}_{product.get('id', i)}_{cart_idx}", use_container_width=True, type="primary"):
                            if cart_system.remove_from_cart(cart['_id'], product.get('id', '')):
                                st.success("Removed!")
                                time.sleep(0.5)
                                st.rerun()
                            else:
                                st.error("Failed to remove")
                    
                    st.markdown("---")
            
            # Cart actions at bottom
            col_x, col_y, col_z = st.columns(3)
            with col_x:
                if st.button("🗑️ Delete Cart", key=f"delete_cart_{cart['_id']}", use_container_width=True):
                    if cart_system.delete_cart(cart['_id']):
                        st.success("Cart deleted!")
                        time.sleep(0.5)
                        st.rerun()
            with col_y:
                if products:
                    if st.button("View Products", key=f"view_{cart['_id']}", use_container_width=True):
                        st.write(f"Cart: {cart['name']}")
                        for p in products:
                            st.write(f"- {p.get('name', 'Unknown')}")
            with col_z:
                if st.button("Ask Assistant", key=f"assist_{cart['_id']}", use_container_width=True):
                    assistant = BuyAssistant()
                    response = assistant.ask_assistant(f"Tell me about the products in my cart '{cart['name']}'", [cart])
                    st.info(response)
