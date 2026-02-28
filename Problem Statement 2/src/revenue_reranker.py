from typing import Dict, List, Any

class RevenueReRanker:
    """Revenue-Calibrated Re-Ranker"""
    def __init__(self) -> None:
        pass

    def get_beta(self, user_dna: Dict[str, Any]) -> float:
        tier = user_dna.get("price_tier", "Standard")
        if tier == "Premium":
            return 0.35
        elif tier == "Standard":
            return 0.20
        else:
            return 0.08

    def rerank(self, scored_items: List[Dict[str, Any]], user_dna: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Score_i = σ(P_add_i) × (1 + β_segment × ΔAOV_normalized_i)
        """
        beta = self.get_beta(user_dna)

        for item in scored_items:
            p_add = item["p_add"]
            # Sigmoid is generally applied to logits, but if we assume p_add is a probability [0, 1] 
            # we can use it directly or apply a mock curve. Using it directly for this mock:
            sigma_p_add = max(0.0, min(1.0, p_add)) 
            
            delta_aov = item["delta_aov_norm"]
            
            revenue_score = sigma_p_add * (1.0 + (beta * delta_aov))
            item["revenue_score"] = revenue_score

        # Sort by the new calibrated score descending
        scored_items.sort(key=lambda x: x["revenue_score"], reverse=True)
        return scored_items
