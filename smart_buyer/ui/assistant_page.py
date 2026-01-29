# smart_buyer/ui/assistant_page.py
"""
Assistant page UI
"""

import streamlit as st
from datetime import datetime
from ..carts.cart_system import CartSystem
from ..services.buy_assistant import BuyAssistant

def assistant_page():
    """Buy Assistant page"""
    st.title("🤖 Buy Assistant")
    st.markdown("Ask me anything about shopping, products, or your carts!")
    
    # Display cart context if available
    cart_system = CartSystem()
    carts = cart_system.get_user_carts()
    
    if carts:
        with st.expander("📋 Your Cart Contents", expanded=False):
            for cart in carts:
                st.write(f"**{cart['name']}:**")
                for product in cart.get('products', [])[:5]:
                    st.write(f" * {product.get('name', 'Unknown')[:70]} - {product.get('price', 'N/A')}")
                if len(cart.get('products', [])) > 5:
                    st.write(f"... and {len(cart.get('products', [])) - 5} more items")
    
    # Question input
    question = st.text_area("What would you like to know?", 
                           placeholder="e.g., Which smartphone is best for gaming? Should I buy this laptop? Compare items in my cart...",
                           height=100)
    
    if st.button("Ask Assistant", type="primary", use_container_width=True):
        if question.strip():
            with st.spinner("Thinking..."):
                assistant = BuyAssistant()
                response = assistant.ask_assistant(question, carts)
            
            # Display response
            st.markdown("---")
            st.subheader("Assistant Response:")
            st.write(response)
            
            # Save to history
            if 'assistant_history' not in st.session_state:
                st.session_state.assistant_history = []
            
            st.session_state.assistant_history.append({
                "question": question,
                "response": response,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
        else:
            st.error("Please enter a question")
    
    # Show history if available
    if st.session_state.get('assistant_history'):
        with st.expander("Conversation History", expanded=False):
            for item in reversed(st.session_state.assistant_history[-5:]):  # Last 5 items
                st.markdown(f"**Q:** {item['question'][:100]}...")
                st.markdown(f"**A:** {item['response'][:200]}...")
                st.caption(f"{item['timestamp']}")
                st.markdown("---")
