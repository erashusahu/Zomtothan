from typing import List, Dict, Any

class HardConstraintFilter:
    def __init__(self) -> None:
        self.item_metadata = {
            "History_Item_3": {"is_veg": False, "oos": False},
            "ANN_Item_5": {"is_veg": True, "oos": True}, # Out of stock
        }

    def filter_candidates(self, candidates: List[str], current_cart: List[str], user_dna: Dict[str, Any]) -> List[str]:
        """Applies O(n) filters: Dietary mask, OOS, Already in Cart."""
        valid_candidates = []
        is_user_strict_veg = "Veg" in user_dna.get("diet", [])

        cart_set = set(current_cart)

        for item in candidates:
            # 1. Already in cart filter
            if item in cart_set:
                continue
                
            meta = self.item_metadata.get(item, {"is_veg": True, "oos": False})
            
            # 2. Veg mask
            if is_user_strict_veg and not meta["is_veg"]:
                continue
            
            # 3. OOS filter
            if meta["oos"]:
                continue
                
            valid_candidates.append(item)

        return valid_candidates
