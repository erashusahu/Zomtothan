import random
import time
from typing import Dict, List, Any

class BanditExploration:
    """LinUCB Contextual Bandit Layer"""
    def __init__(self) -> None:
        pass

    def apply_exploration(self, ranked_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Takes top-20 items and adds LinUCB exploration bonus."""
        time.sleep(0.015) # simulate 15ms
        
        # We only operate on the top 20
        top_20 = ranked_items[:20]
        
        for item in top_20:
            # Mock exploration bonus: random small bump simulating uncertainty bound
            exploration_bonus = random.uniform(0.0, 0.05)
            # Boost specific items for 72hr coldstart simulation
            if "New_Item" in item["item_id"]:
                 exploration_bonus *= 2.0
            
            item["final_bandit_score"] = item["revenue_score"] + exploration_bonus

        # Resort the top 20 based on the bandit score
        top_20.sort(key=lambda x: x["final_bandit_score"], reverse=True)
        
        # Replace the top 20 in the full list
        ranked_items[:20] = top_20
        return ranked_items
