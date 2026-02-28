from typing import Dict, List, Any
import time

class BusinessRules:
    """Deterministic Guardrails"""
    def __init__(self) -> None:
        self.item_metadata = {
            "Drink_Item_3": "Drinks",
            "ANN_Item_1": "Sides",
            "History_Item_2": "Mains"
        }

    def apply_guardrails(self, ranked_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Ensures >=1 drink, no duplicate categories beyond slot limit."""
        time.sleep(0.015) # simulate 15ms latency
        final_top_8 = []
        
        has_drink = False
        cat_counts = {}

        # Look for the first drink
        for item in ranked_items:
            # We fetch metadata, fallback to Sides if unknown
            cat = self.item_metadata.get(item["item_id"], "Unknown")
            if cat == "Drinks" and not has_drink:
                final_top_8.append(item)
                has_drink = True
                cat_counts[cat] = cat_counts.get(cat, 0) + 1
                break

        # Fill the rest, enforcing simple diversity rules 
        # (e.g. max 3 items of the same category)
        for item in ranked_items:
            if len(final_top_8) >= 8:
                break
                
            if item in final_top_8: continue # skip the enforced drink
                
            cat = self.item_metadata.get(item["item_id"], "Unknown")
            
            # Simple diversity check
            if cat_counts.get(cat, 0) >= 3:
                continue

            # Check price diversity against existing
            # If item is identical price to the immediate previous one, maybe skip
            if len(final_top_8) > 0 and abs(item["raw_price"] - final_top_8[-1]["raw_price"]) < 0.5:
                # skip overly similar priced items
                continue

            final_top_8.append(item)
            cat_counts[cat] = cat_counts.get(cat, 0) + 1

        return final_top_8
