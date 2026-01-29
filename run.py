"""
Wrapper script to run the Smart Buyer Streamlit app
Run this from the parent directory: python run.py
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import and run the app
from smart_buyer.app import main

if __name__ == "__main__":
    main()
