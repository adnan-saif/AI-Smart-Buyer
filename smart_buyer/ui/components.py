# smart_buyer/ui/components.py
"""
UI components: modals and helpers
"""

import streamlit as st
import time
from datetime import datetime
from ..carts.cart_system import CartSystem
from ..services.buy_assistant import BuyAssistant

def show_add_to_cart_modal():
    """Show modal for adding to cart - FIXED"""
    if not st.session_state.get('cart_to_add_to'):
        return
    
    product = st.session_state.cart_to_add_to
    
    # Create a modal-like container
    st.markdown("---")
    with st.container():
        st.markdown(
        f"""
        <div class="product-title-card overview-product-title">
            🛒 Add to Cart: {product.get('name', 'Unknown')}
        </div>
        """,
        unsafe_allow_html=True
        )
        st.markdown(" ")
        
        cart_system = CartSystem()
        carts = cart_system.get_user_carts()
        
        # Option to create new cart
        with st.expander("Create New Cart", expanded=False):
            new_cart_name = st.text_input("Cart Name:", 
                                        value=f"My Cart {datetime.now().strftime('%Y-%m-%d')}",
                                        key="new_cart_name_input")
            
            if st.button("Create & Add", key="create_new_cart", use_container_width=True, type="primary"):
                if new_cart_name.strip():
                    cart_id = cart_system.create_cart(new_cart_name)
                    success = cart_system.add_to_cart(cart_id, product)
                    if success:
                        st.success(f"✅ Created '{new_cart_name}' and added product!")
                        time.sleep(1)
                        # Reset modal state
                        st.session_state.show_add_to_cart_modal = False
                        st.session_state.cart_to_add_to = None
                        st.rerun()
                    else:
                        st.error("❌ Failed to create cart")
                else:
                    st.error("Please enter a cart name")

        # Create for the modal
        if carts:
            cart_names = [cart['name'] for cart in carts]
            selected_cart = st.selectbox("Select existing cart:", cart_names, key="cart_select_modal")
            
            col_add, col_close = st.columns([2, 1])

            with col_add:
                if st.button("Add to Selected Cart", key="add_to_existing", use_container_width=True, type="primary"):
                    # Find the selected cart
                    selected_cart_obj = None
                    for cart in carts:
                        if cart['name'] == selected_cart:
                            selected_cart_obj = cart
                            break
                    
                    if selected_cart_obj:
                        success = cart_system.add_to_cart(selected_cart_obj['_id'], product)
                        if success:
                            st.success(f"✅ Added to '{selected_cart}'!")
                            time.sleep(1)
                            # Reset modal state
                            st.session_state.show_add_to_cart_modal = False
                            st.session_state.cart_to_add_to = None
                            st.rerun()
                        else:
                            st.error("❌ Failed to add to cart")
            with col_close:    
                # Close button
                if st.button("✕ Close", key="close_modal", use_container_width=True):
                    st.session_state.show_add_to_cart_modal = False
                    st.session_state.cart_to_add_to = None
                    st.rerun()

        else:
            st.info("No existing carts found.")

def ask_assistant_modal(product):
    """Ask assistant about product - STATE SAFE"""

    st.markdown("---")
    st.subheader("🤖 Ask Assistant About This Product")

    question = st.text_area(
        "What would you like to ask?",
        placeholder="e.g., Is this worth the price? What are pros and cons?",
        height=120,
        key="assistant_question_input"
    )

    col1, col2 = st.columns([2, 1])

    with col1:
        if st.button("Ask Assistant", type="primary", use_container_width=True):
            if not question.strip():
                st.error("Please enter a question")
                return

            with st.spinner("🤖 Thinking..."):
                assistant = BuyAssistant()

                # TEMP CART CONTEXT (IMPORTANT)
                cart_system = CartSystem()
                user_carts = cart_system.get_user_carts()

                # ALSO include current product context
                product_context_cart = {
                    "name": "Current Selected Product",
                    "products": [product]
                }

                combined_context = user_carts + [product_context_cart]

                response = assistant.ask_assistant(
                    f"About this product: {product['name']}. Question: {question}",
                    combined_context
                )

            st.markdown("### Assistant Response")
            st.write(response)

            # Save last response
            st.session_state.last_assistant_response = response

    with col2:
        if st.button("✕ Close", use_container_width=True):
            st.session_state.show_assistant_modal = False
            st.session_state.assistant_product = None
            st.session_state.pop("assistant_question_input", None)
            st.rerun()
