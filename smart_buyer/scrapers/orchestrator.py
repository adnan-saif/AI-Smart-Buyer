# smart_buyer/scrapers/orchestrator.py
"""
Sequential scraping orchestrator
"""

import streamlit as st
from .amazon import scrape_amazon_top5
from .flipkart import scrape_flipkart_top5
from .myntra import myntra_top_5
from .croma import scrape_croma_top5
from .reliance import scrape_reliance_digital
from ..core.threading_utils import run_in_thread

def scrape_all_sites_sequential(query: str):
    """Run all 5 scrapers sequentially"""
    all_products = []
    
    # List of scrapers to run
    scrapers = [
        ("Amazon", scrape_amazon_top5),
        ("Flipkart", scrape_flipkart_top5),
        ("Myntra", myntra_top_5),
        ("Croma", scrape_croma_top5),
        ("Reliance Digital", scrape_reliance_digital)
    ]
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for idx, (site_name, scraper_func) in enumerate(scrapers):
        try:
            status_text.text(f"📦 Scraping {site_name}...")
            progress_bar.progress((idx + 1) / len(scrapers))
            
            # Run each scraper in its own thread
            products = run_in_thread(scraper_func, query)
            all_products.extend(products)
            
        except Exception as e:
            st.error(f"Error scraping {site_name}: {e}")
    
    progress_bar.progress(1.0)
    status_text.text("✅ Scraping complete!")
    
    return all_products
