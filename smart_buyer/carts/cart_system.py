# smart_buyer/carts/cart_system.py
"""
Cart system - MongoDB-based cart/collection system - FIXED
"""

import streamlit as st
from datetime import datetime
import time
from pymongo import MongoClient
from bson import ObjectId
from ..config.settings import MONGODB_URI

# MongoDB Setup
try:
    client = MongoClient(MONGODB_URI)
    db = client.smart_buyer
    carts_collection = db.carts
except:
    pass

class CartSystem:
    """MongoDB-based cart/collection system - FIXED"""
    
    @staticmethod
    def create_cart(cart_name: str, user_id: str = "default_user") -> str:
        """Create a new collection/cart"""
        cart = {
            "name": cart_name,
            "user_id": user_id,
            "products": [],
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        try:
            result = carts_collection.insert_one(cart)
            return str(result.inserted_id)
        except:
            # If MongoDB fails, use session state
            if 'temp_carts' not in st.session_state:
                st.session_state.temp_carts = []
            cart_id = f"temp_{len(st.session_state.temp_carts) + 1}"
            cart['_id'] = cart_id
            st.session_state.temp_carts.append(cart)
            return cart_id
    
    @staticmethod
    def add_to_cart(cart_id: str, product: dict) -> bool:
        """Add product to a cart - FIXED"""
        try:
            if cart_id.startswith("temp_"):
                # Handle temp carts in session state
                for cart in st.session_state.temp_carts:
                    if cart['_id'] == cart_id:
                        # Add unique ID to product
                        product_with_meta = {
                            **product,
                            "added_at": datetime.now(),
                            "id": f"prod_{len(cart['products']) + 1}_{time.time()}"
                        }
                        cart['products'].append(product_with_meta)
                        cart['updated_at'] = datetime.now()
                        return True
                return False
            else:
                # MongoDB carts
                cart_id = ObjectId(cart_id)
                product_with_meta = {
                    **product,
                    "added_at": datetime.now(),
                    "id": str(ObjectId())
                }
                
                result = carts_collection.update_one(
                    {"_id": cart_id},
                    {
                        "$push": {"products": product_with_meta},
                        "$set": {"updated_at": datetime.now()}
                    }
                )
                return result.modified_count > 0
        except Exception as e:
            st.error(f"Error adding to cart: {e}")
            return False
    
    @staticmethod
    def get_user_carts(user_id: str = "default_user") -> list:
        """Get all carts for a user - FIXED"""
        carts = []
        try:
            # Get from MongoDB
            mongo_carts = list(carts_collection.find({"user_id": user_id}))
            for cart in mongo_carts:
                cart["_id"] = str(cart["_id"])
                carts.append(cart)
        except:
            pass
        
        # Add temp carts from session state
        if 'temp_carts' in st.session_state:
            for cart in st.session_state.temp_carts:
                carts.append(cart)
        
        return carts
    
    @staticmethod
    def remove_from_cart(cart_id: str, product_id: str) -> bool:
        """Remove product from cart"""
        try:
            if cart_id.startswith("temp_"):
                # Handle temp carts
                for cart in st.session_state.temp_carts:
                    if cart['_id'] == cart_id:
                        cart['products'] = [p for p in cart['products'] if p.get('id') != product_id]
                        cart['updated_at'] = datetime.now()
                        return True
                return False
            else:
                # MongoDB carts
                cart_id = ObjectId(cart_id)
                result = carts_collection.update_one(
                    {"_id": cart_id},
                    {
                        "$pull": {"products": {"id": product_id}},
                        "$set": {"updated_at": datetime.now()}
                    }
                )
                return result.modified_count > 0
        except:
            return False
    
    @staticmethod
    def delete_cart(cart_id: str) -> bool:
        """Delete entire cart"""
        try:
            if cart_id.startswith("temp_"):
                # Handle temp carts
                st.session_state.temp_carts = [c for c in st.session_state.temp_carts if c['_id'] != cart_id]
                return True
            else:
                # MongoDB carts
                cart_id = ObjectId(cart_id)
                result = carts_collection.delete_one({"_id": cart_id})
                return result.deleted_count > 0
        except:
            return False
    
    @staticmethod
    def get_cart_names() -> list:
        """Get list of cart names"""
        carts = CartSystem.get_user_carts()
        return [cart['name'] for cart in carts]
