# smart_buyer/ui/product_page.py
"""
Product page UI
"""

from itertools import product
import streamlit as st
from ..core.threading_utils import run_in_thread
from ..details.router import get_product_details
from ..services.price_history import get_price_info
from ..services.youtube_reviews import get_youtube_reviews
from .components import show_add_to_cart_modal, ask_assistant_modal

def product_page():
    """Individual product details page"""
    if not st.session_state.get('selected_product'):
        st.error("No product selected")
        if st.button("← Back to Results"):
            st.session_state.page = "search"
            st.rerun()
        return
    
    product = st.session_state.selected_product
    
    # Back button
    if st.button("← Back to Results"):
        st.session_state.page = "search"
        st.rerun()
    
    st.markdown(
        f"""
        <div class="product-title-card overview-product-title">
            {product['name']}
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Product header with tabs
    tabs = st.tabs(["📠 Overview", "🎲 Specifications", "💬 Reviews", "💶 Price History", "🎬 YouTube Reviews"])
    
    with tabs[0]:  # Overview tab
        col1, col2 = st.columns([1, 2])
        
        with col1:
            if product.get('image_url') and product['image_url'] != 'N/A':
                st.image(product['image_url'], width=400)
            else:
                st.info("No image available")
        
        with col2:
            col3, col4 = st.columns(2)
            with col3:
                st.metric("Price", product.get('price', 'N/A'))
                st.metric("Rating", product.get('rating', 'N/A'))
            with col4:
                st.metric("Reviews", product.get('ratings_count', 'N/A'))
                st.metric("Source", product.get('source', 'N/A').upper())
                
            # Action buttons
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("🛒 Add to Cart", type="primary", use_container_width=True, key="add_cart_main"):
                    st.session_state.show_add_to_cart_modal = True
                    st.session_state.cart_to_add_to = product
                    st.rerun()
            
            with col_b:
                if product.get('product_url') and product['product_url'] != 'N/A':
                    st.link_button("🌐 Visit Store", product['product_url'], use_container_width=True)
            
            if st.button("🤖 Ask Assistant", use_container_width=True, key="ask_assistant_main"):
                st.session_state.show_assistant_modal = True
                st.session_state.assistant_product = product
                st.rerun()
    
    with tabs[1]:  # Specifications tab
        show_specifications_tab(product)
    
    with tabs[2]:  # Reviews tab
        show_reviews_tab(product)
    
    with tabs[3]:  # Price History tab
        show_price_history_tab(product)
    
    with tabs[4]:  # YouTube Reviews tab
        show_youtube_reviews_tab(product)
    
    # Show modal if triggered
    if st.session_state.get('show_add_to_cart_modal'):
        show_add_to_cart_modal()
    
    # Show assistant modal if triggered
    if st.session_state.get("show_assistant_modal"):
        ask_assistant_modal(st.session_state.assistant_product)

def show_specifications_tab(product):
    """Show specifications tab"""
    st.subheader("🎲 Specifications")
    st.markdown("---")
    
    if not product.get('details_loaded'):
        if st.button("Load Specifications", type="secondary", use_container_width=True):
            with st.spinner("Loading specifications..."):
                try:
                    details = run_in_thread(get_product_details, product['product_url'], product['source'])
                    if details:
                        product['details'] = details
                        product['details_loaded'] = True
                        st.rerun()
                    else:
                        st.error("Failed to load specifications")
                except Exception as e:
                    st.error(f"Error: {e}")
    else:
        details = product.get('details', {})
        specs = details.get('specifications', {})
        
        if specs:
            # Group specifications by section but keep original logic
            section_cache = {}  # Track which sections we've seen
            
            for key, value in specs.items():
                if " - " in key:
                    section, subkey = key.split(" - ", 1)
                    
                    # Skip if subkey is empty
                    if not subkey.strip():
                        continue
                        
                    # If this is the first item for this section, create expander
                    if section not in section_cache:
                        section_cache[section] = True
                        # Create a container for this section
                        with st.expander(f"{section}", expanded=True):
                            # Write this first item
                            st.write(f"**{subkey}:** {value}")
                            # Now find and add all other items for this section
                            for k2, v2 in specs.items():
                                if k2 != key and k2.startswith(f"{section} - "):
                                    subkey2 = k2.split(" - ", 1)[1]
                                    if subkey2.strip():  # Skip empty
                                        st.write(f"**{subkey2}:** {v2}")
                    # Items already added above, so skip here
                    continue
                else:
                    # Non-grouped specs
                    st.write(f"**{key}:** {value}")
        else:
            st.info("No specifications available")

def show_reviews_tab(product):
    """Show reviews tab"""
    st.subheader("💬 Customer Reviews")
    st.markdown("---")
    
    if not product.get('details_loaded'):
        st.info("Load specifications first to see reviews")
    else:
        details = product.get('details', {})
        reviews = details.get('reviews', [])
        
        if reviews:
            for i, review in enumerate(reviews, 1):
                with st.container():
                    # Rating stars
                    rating = review.get('rating', 'N/A')
                    if rating != 'N/A':
                        try:
                            rating_num = float(rating.split('/')[0])
                            stars = "⭐" * int(rating_num)
                            st.write(f"{stars} ({rating})")
                        except:
                            st.write(f"**Rating:** {rating}")
                    
                    # Review text
                    text = review.get('text', review.get('summary', 'N/A'))
                    if text and text != 'N/A':
                        st.write(text)
                    
                    # Reviewer info
                    col1, col2 = st.columns(2)
                    with col1:
                        if review.get('reviewer'):
                            st.caption(f"👤 {review['reviewer']}")
                    with col2:
                        if review.get('date'):
                            st.caption(f"📅 {review['date']}")
                    
                    st.markdown("---")
        else:
            st.info("No reviews available")

def show_price_history_tab(product):
    """Show price history tab"""
    st.subheader("💵 Price History")
    st.markdown("---")
    
    if not product.get('price_history_loaded'):
        if st.button("Check Price History", type="secondary", use_container_width=True):
            with st.spinner("Fetching price history..."):
                try:
                    price_info = run_in_thread(get_price_info, product['product_url'])
                    if price_info and price_info.get('success'):
                        product['price_history'] = price_info
                        product['price_history_loaded'] = True
                        st.rerun()
                    else:
                        st.error("Failed to load price history")
                except Exception as e:
                    st.error(f"Error: {e}")
    else:
        history = product.get('price_history', {})
        
        if history.get('success'):
            # Display price metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Current Price", history.get('current_price', 'N/A'))
            with col2:
                st.metric("MRP", history.get('mrp', 'N/A'))
            with col3:
                discount = history.get('discount', 'N/A')
                if discount != 'N/A':
                    st.metric("Discount", discount)
                else:
                    st.metric("Discount", "N/A")
            
            st.markdown("---")
            st.subheader("Price Metrics")

            # Historical prices
            col4, col5, col6 = st.columns(3)
            with col4:
                st.metric("Lowest Ever", history.get('lowest_price', 'N/A'))
            with col5:
                st.metric("Average", history.get('average_price', 'N/A'))
            with col6:
                st.metric("Highest Ever", history.get('highest_price', 'N/A'))

            st.markdown("---")            

            # Price drops
            drops = history.get('price_drops', [])
            if drops:
                st.subheader("Price Drops")
                for drop in drops:
                    with st.expander(f"Drop on {drop.get('date', 'Unknown date')}", expanded=True):
                        col_a, col_b, col_c = st.columns(3)
                        with col_c:
                            st.write(f"**Old Price:** {drop.get('old_price', 'N/A')}")
                        with col_b:
                            st.write(f"**New Price:** {drop.get('new_price', 'N/A')}")
                        with col_a:
                            if drop.get('drop_percent'):
                                st.success(f"↓ {drop['drop_percent']}")
            
            if history.get('price_url'):
                st.link_button("View Full Price History", history['price_url'], use_container_width=True, type="primary")
        else:
            st.error("No price history available")

def show_youtube_reviews_tab(product):
    """Show YouTube reviews tab"""
    st.subheader("🎬 YouTube Review Videos")
    st.markdown("---")
    
    if not product.get('youtube_reviews_loaded'):
        if st.button("Find YouTube Reviews", type="secondary", use_container_width=True):
            with st.spinner("Searching YouTube..."):
                videos = get_youtube_reviews(product['name'])
                if videos:
                    product['youtube_videos'] = videos
                    product['youtube_reviews_loaded'] = True
                    st.success(f"Found {len(videos)} videos")
                    st.rerun()
                else:
                    st.warning("No YouTube reviews found")
    else:
        videos = product.get('youtube_videos', [])
        if videos:
            for video in videos:
                with st.container():
                    col1, col2 = st.columns([1, 3])
                    
                    with col1:
                        if video.get('thumbnail'):
                            st.image(video['thumbnail'], width=120)
                    
                    with col2:
                        st.markdown(f"**{video['title']}**")
                        st.caption(f"📺 Channel: {video['channel']}")
                        
                        if st.button("Watch", key=video['video_id']):
                            st.markdown(f"[Open in YouTube]({video['url']})")
                    
                    st.markdown("---")
        else:
            st.info("No YouTube reviews found")
