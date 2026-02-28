import time
from typing import Dict, List, Any

class SessionContextBuilder:
    def __init__(self) -> None:
        # Mock Feature Store data
        self.user_dna_store = {
            "U1": {"taste_vector": [0.1]*128, "price_tier": "Premium", "diet": ["Veg"]}
        }
        self.menu_cache = {
            "I1": {"category": "Mains", "price": 10.0},
            "I2": {"category": "Drinks", "price": 2.5}
        }

    def fetch_user_dna(self, user_id: str) -> Dict[str, Any]:
        """Simulates parallel fetch from Vertex AI Feature Store (~5ms)"""
        # In a real system this would be async network call
        start = time.time()
        dna = self.user_dna_store.get(user_id, {"taste_vector": [0]*128, "price_tier": "Standard", "diet": []})
        time.sleep(0.005) # mock 5ms latency
        return dna

    def build_cart_context(self, current_cart: List[str]) -> Dict[str, Any]:
        """Builds incremental cart embedding and checks for missing gaps."""
        category_counts = {"Mains": 0, "Sides": 0, "Drinks": 0, "Desserts": 0}
        total_price = 0.0
        
        for item_id in current_cart:
            item_data = self.menu_cache.get(item_id, {})
            cat = str(item_data.get("category", "Unknown"))
            if cat in category_counts:
                category_counts[cat] += 1
            total_price += float(item_data.get("price", 0.0))

        missing_flags = {
            "missing_drink": category_counts["Drinks"] == 0,
            "missing_side": category_counts["Sides"] == 0,
            "missing_dessert": category_counts["Desserts"] == 0
        }

        # Simplified embedding: just track the fact it has a length and categories
        cart_embedding = {"length": len(current_cart), "cats": category_counts}

        return {
            "category_counts": category_counts,
            "missing_flags": missing_flags,
            "total_price": total_price,
            "avg_item_price": total_price / max(1, len(current_cart)),
            "cart_embedding": cart_embedding
        }
