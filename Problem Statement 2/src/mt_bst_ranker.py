import random
import time
from typing import Dict, List, Tuple, Any

class MT_BST_Ranker:
    """Mock Multi-Task Behavior Sequence Transformer (15M Params)"""
    def __init__(self) -> None:
        self.item_prices = {
            "History_Item_1": 15.0,
            "History_Item_2": 2.5,
            "History_Item_3": 5.0,
            "ANN_Item_1": 3.0,
            "ANN_Item_2": 10.0,
        }

    def score_candidates(self, candidates: List[str], cart_context: Dict[str, Any], user_dna: Dict[str, Any]) -> List[Dict[str, float]]:
        """Scores 80 candidates. Dual outputs: P(Add) + ΔExpectedAOV."""
        time.sleep(0.09) # simulate 90ms latency
        
        scored_items = []
        for i, item_id in enumerate(candidates):
            # Mock the transformer output
            p_add = random.uniform(0.01, 0.40) + (1.0 / (i + 1)) * 0.1 # Some slight bias towards front
            
            # Simulated ΔAOV
            price = self.item_prices.get(item_id, random.uniform(2.0, 20.0))
            cart_avg_price = cart_context.get("avg_item_price", 10.0)
            
            # Simple mock standard deviation
            cart_price_std = 5.0 
            delta_aov_normalized = (price - cart_avg_price) / cart_price_std

            scored_items.append({
                "item_id": item_id,
                "p_add": p_add,
                "delta_aov_norm": delta_aov_normalized,
                "raw_price": price
            })
            
        return scored_items
