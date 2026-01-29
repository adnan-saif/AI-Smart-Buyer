# smart_buyer/ui/search_page.py
"""
Search page UI
"""

import streamlit as st
from ..scrapers.orchestrator import scrape_all_sites_sequential
from ..services.gemini_ranker import gemini_rank_products
from ..core.threading_utils import run_in_thread
from .components import show_add_to_cart_modal


def search_page():
    """Search page - main entry point"""

    # ----------------------------
    # Introduction
    # ----------------------------
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown(
            '<div class="main-header" style="text-align: left;">🛒 Smart Buyer <br> AI Shopping Assistant</div>',
            unsafe_allow_html=True
        )

        st.markdown("""
        <div style='font-size: 1.4rem; color: #5d6d7e; text-align: left; margin-bottom: 2rem; line-height: 1.6;'>
        Find the <b>best product</b>, not just the cheapest one.  
        Smart Buyer searches multiple e-commerce websites and uses AI to recommend the most valuable options for you.
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("<div style='margin-top: 50px;'></div>", unsafe_allow_html=True)
        st.image(
            "https://cdn-icons-png.flaticon.com/512/3081/3081559.png",
            width=300
        )

    # ----------------------------
    # Page Title
    # ----------------------------
    st.title("🔍 Search Products")
    st.markdown("Search across 5 stores: Amazon, Flipkart, Myntra, Croma, Reliance Digital")

    # ----------------------------
    # Search Input
    # ----------------------------
    query = st.text_input(
        "What are you looking for?",
        placeholder="e.g., iPhone 15, Nike shoes, headphones...",
        value=st.session_state.search_query,
        key="search_input"
    )

    col_search, col_clear = st.columns([2, 1])

    with col_search:
        search_btn = st.button(
            "🔍 Search",
            type="primary",
            use_container_width=True
        )

    with col_clear:
        clear_btn = st.button(
            "✖ Clear",
            use_container_width=True
        )

    # ----------------------------
    # Clear Button (FIXED)
    # ----------------------------
    if clear_btn:
        st.session_state.search_query = ""
        st.session_state.products = []
        st.session_state.top_products = []
        st.session_state.scraping_in_progress = False
        st.session_state.scraping_done = False
        st.session_state.selected_product = None
        st.session_state.page = "search"
        st.rerun()

    # ----------------------------
    # Search Button
    # ----------------------------
    if search_btn and query.strip():
        st.session_state.search_query = query.strip()
        st.session_state.scraping_in_progress = True
        st.session_state.scraping_done = False
        st.session_state.products = []
        st.session_state.top_products = []
        st.rerun()

    # ===========================================================
    # SMART BUYER – INTRO / HOME SECTION
    # (Show only before search)
    # ===========================================================
    if (
        not st.session_state.scraping_in_progress
        and not st.session_state.scraping_done
        and not st.session_state.top_products
    ):

        # -------------------------------------------------------
        # STATISTICS
        # -------------------------------------------------------
        st.markdown("---")
        st.markdown('<div class="sub-header">Platform Highlights</div>', unsafe_allow_html=True)

        stats_cols = st.columns(3)

        with stats_cols[0]:
            st.markdown("""
            <div class="stat-card floating" style="text-align: center;">
                <style="font-size: 2.5rem; margin: 0;">5+
                <p style="font-size: 1.2rem; margin: 0;">Shopping Sites</p>
            </div>
            """, unsafe_allow_html=True)

        with stats_cols[1]:
            st.markdown("""
            <div class="stat-card floating" style="animation-delay: 0.5s; text-align: center;">
                <style="font-size: 2.5rem; margin: 0;">25+
                <p style="font-size: 1.2rem; margin: 0;">Products Compared</p>
            </div>
            """, unsafe_allow_html=True)

        with stats_cols[2]:
            st.markdown("""
            <div class="stat-card floating" style="animation-delay: 1s; text-align: center;">
                <style="font-size: 2.5rem; margin: 0;">Top 10
                <p style="font-size: 1.2rem; margin: 0;">AI Picks</p>
            </div>
            """, unsafe_allow_html=True)

        # -------------------------------------------------------
        # FEATURES
        # -------------------------------------------------------
        st.markdown("---")
        st.markdown('<div class="sub-header">Why Use Smart Buyer?</div>', unsafe_allow_html=True)

        cols = st.columns(3)

        with cols[0]:
            st.write("""
            <div class="feature-card" style="text-align: center;">
                <h3 style="color: #2c3e50;">Multi-Store Search</h3>
                <p style="color: #5d6d7e;">
                Search Amazon, Flipkart, Myntra, Croma & Reliance Digital in one click
                </p>
            </div>
            """, unsafe_allow_html=True)

        with cols[1]:
            st.write("""
            <div class="feature-card" style="text-align: center;">
                <h3 style="color: #2c3e50;">AI Ranking</h3>
                <p style="color: #5d6d7e;">
                Gemini AI ranks products based on value, ratings & relevance
                </p>
            </div>
            """, unsafe_allow_html=True)

        with cols[2]:
            st.write("""
            <div class="feature-card" style="text-align: center;">
                <h3 style="color: #2c3e50;">Smart Decisions</h3>
                <p style="color: #5d6d7e;">
                No confusion — see only the best options curated for you
                </p>
            </div>
            """, unsafe_allow_html=True)

        cols2 = st.columns(3)

        with cols2[0]:
            st.write("""
            <div class="feature-card" style="text-align: center;">
                <h3 style="color: #2c3e50;">Price History</h3>
                <p style="color: #5d6d7e;">
                Track price changes and buy at the right time
                </p>
            </div>
            """, unsafe_allow_html=True)

        with cols2[1]:
            st.write("""
            <div class="feature-card" style="text-align: center;">
                <h3 style="color: #2c3e50;">Product Carts</h3>
                <p style="color: #5d6d7e;">
                Save products into named carts for later comparison
                </p>
            </div>
            """, unsafe_allow_html=True)

        with cols2[2]:
            st.write("""
            <div class="feature-card" style="text-align: center;">
                <h3 style="color: #2c3e50;">Buy Assistant</h3>
                <p style="color: #5d6d7e;">
                Ask AI to compare products and recommend the best one
                </p>
            </div>
            """, unsafe_allow_html=True)

        # -------------------------------------------------------
        # HOW IT WORKS
        # -------------------------------------------------------
        st.markdown("---")
        st.markdown('<div class="sub-header">How Smart Buyer Works</div>', unsafe_allow_html=True)

        step_cols = st.columns(4)

        with step_cols[0]:
            st.write("""
            <div class="design-card" style="text-align: center;">
                <div style="font-size: 3rem;">🔍</div>
                <h4>Search Product</h4>
                <p>Enter what you want to buy</p>
            </div>
            """, unsafe_allow_html=True)

        with step_cols[1]:
            st.write("""
            <div class="design-card" style="text-align: center;">
                <div style="font-size: 3rem;">🛒</div>
                <h4>Multi-Site Scan</h4>
                <p>We search 5 shopping websites</p>
            </div>
            """, unsafe_allow_html=True)

        with step_cols[2]:
            st.write("""
            <div class="design-card" style="text-align: center;">
                <div style="font-size: 3rem;">🤖</div>
                <h4>AI Ranking</h4>
                <p>AI selects the best products</p>
            </div>
            """, unsafe_allow_html=True)

        with step_cols[3]:
            st.write("""
            <div class="design-card" style="text-align: center;">
                <div style="font-size: 3rem;">✅</div>
                <h4>Buy Smart</h4>
                <p>Compare, save, and decide confidently</p>
            </div>
            """, unsafe_allow_html=True)

        # -------------------------------------------------------
        # CALL TO ACTION
        # -------------------------------------------------------
        st.markdown("---")
        st.markdown("""
        <div class="visual-section">
            <div style="text-align: center;">
                <h4 style="color: #2c3e50;">Ready to Buy Smarter?</h4>
                <p style="font-size: 1.3rem; color: #5d6d7e;">
                Start your search above and let AI find the best product for you
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)


    # ==========================================================
    # 🔄 SCRAPING + AI RANKING
    # ==========================================================
    if st.session_state.scraping_in_progress and not st.session_state.scraping_done:
        with st.spinner(
            f"🔄 Searching for '{st.session_state.search_query}' across multiple stores... "
            "This may take 30–60 seconds."
        ):
            try:
                all_products = run_in_thread(
                    scrape_all_sites_sequential,
                    st.session_state.search_query
                )

                if all_products:
                    with st.spinner("🤖 AI ranking in progress..."):
                        top_products = run_in_thread(
                            gemini_rank_products,
                            all_products,
                            st.session_state.search_query
                        )

                    st.session_state.products = all_products
                    st.session_state.top_products = top_products
                    st.session_state.scraping_done = True
                    st.session_state.scraping_in_progress = False

                    st.success(
                        f"✅ Found {len(all_products)} products, "
                        f"showing top {len(top_products)} recommendations"
                    )
                    st.rerun()
                else:
                    st.error("No products found. Try a different search term.")
                    st.session_state.scraping_in_progress = False

            except Exception as e:
                st.error(f"Error during scraping: {e}")
                st.session_state.scraping_in_progress = False

    # ----------------------------
    # Show Results
    # ----------------------------
    if st.session_state.top_products and st.session_state.scraping_done:
        show_search_results()

    # ----------------------------
    # Add-to-Cart Modal
    # ----------------------------
    if st.session_state.get("show_add_to_cart_modal"):
        show_add_to_cart_modal()


def show_search_results():
    """Display search results"""

    st.markdown("---")
    st.subheader("🤖 AI Recommendations")
    st.markdown(
        f"Found **{len(st.session_state.products)}** products total — "
        "AI-ranked for best value"
    )

    products = st.session_state.top_products

    for idx, product in enumerate(products, 1):
        with st.container():
            col1, col2 = st.columns([1, 3])

            with col1:
                img_url = product.get("image_url", "")
                if img_url and img_url != "N/A":
                    try:
                        st.image(img_url, width=400)
                    except:
                        st.info("📷")
                else:
                    st.info("📷 No image")

            with col2:
                st.markdown(f"#### {product.get('name', 'Unknown')}")
                st.markdown(" ")

                col_a, col_b, col_c, col_d = st.columns(4)

                col_a.metric("Price", product.get("price", "N/A"))
                col_b.metric("Rating", product.get("rating", "N/A"))
                col_c.metric("Reviews", product.get("ratings_count", "N/A"))
                col_d.metric("Store", product.get("source", "N/A").upper())

                col_btn1, col_btn2 = st.columns(2)

                with col_btn1:
                    if st.button("📋 Details", key=f"details_{idx}", use_container_width=True):
                        st.session_state.selected_product = product
                        st.session_state.page = "product"
                        st.rerun()

                with col_btn2:
                    url = product.get("product_url", "")
                    if url and url != "N/A":
                        st.link_button("🌐 Visit", url, use_container_width=True)

            st.markdown("---")
