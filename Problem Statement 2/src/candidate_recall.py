import time
from typing import Dict, List, Any

class CandidateRecallEngine:
    """Multi-Source Candidate Recall (O(k))"""
    
    def __init__(self) -> None:
        self.catalog = [f"I_{i}" for i in range(1, 201)] # 200 item catalog
        
    def _ann_retrieval(self, cart_context: Dict[str, Any]) -> List[str]:
        """Mock FAISS cart-level vector retrieval. Returns 40 candidates."""
        return [f"ANN_Item_{i}" for i in range(40)]

    def _item2item_graph(self, cart_items: List[str]) -> List[str]:
        """Mock Redis co-occurrence graph. Returns 30 candidates."""
        return [f"I2I_Item_{i}" for i in range(30)]

    def _meal_completion(self, cart_context: Dict[str, Any]) -> List[str]:
        """Conditional gap fill depending on what's missing (15 candidates)."""
        flags = cart_context.get("missing_flags", {})
        candidates = []
        if flags.get("missing_drink"):
             candidates.extend([f"Drink_Item_{i}" for i in range(7)])
        if flags.get("missing_side"):
             candidates.extend([f"Side_Item_{i}" for i in range(8)])
        return candidates

    def _historical_addons(self, user_dna: Dict[str, Any]) -> List[str]:
        """Mock past 10 personalized items."""
        return [f"History_Item_{i}" for i in range(10)]

    def retrieve(self, current_cart: List[str], cart_context: Dict[str, Any], user_dna: Dict[str, Any]) -> List[str]:
        """Fuses 4 sources. Priority weighted. Returns clamped Top 80 unique."""
        time.sleep(0.025) # Simulate latency ~25ms
        
        c1 = self._ann_retrieval(cart_context)
        c2 = self._item2item_graph(current_cart)
        c3 = self._meal_completion(cart_context)
        c4 = self._historical_addons(user_dna)

        # Naive fusion & dedup for the mock
        fused_set = set()
        fused_list = []
        
        for pool in [c1, c2, c3, c4]:
            for item in pool:
                if item not in fused_set:
                    fused_set.add(item)
                    fused_list.append(item)
                    if len(fused_list) >= 80:
                        return fused_list
        return fused_list
