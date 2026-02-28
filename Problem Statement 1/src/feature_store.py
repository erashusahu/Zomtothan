from typing import Dict, List, Union

class FeatureStore:
    def __init__(self) -> None:
        # In a real system, these would be retrieved from a DB/Cache
        self.restaurant_bias_db: Dict[str, float] = {}
    
    def get_merchant_historical_bias(self, merchant_id: str) -> float:
        # Mock retrieval
        return self.restaurant_bias_db.get(merchant_id, 0.0)

    def set_merchant_historical_bias(self, merchant_id: str, bias: float) -> None:
        self.restaurant_bias_db[merchant_id] = bias

    def calculate_order_complexity_score(self, items: List[str]) -> int:
        """Calculates complexity score based on item categories."""
        scores = {
            'beverage': 1,
            'assembled': 4,
            'baked': 6,
            'slow_cook': 8 # average of 7-9
        }
        total_score = sum(scores.get(item, 2) for item in items)
        return total_score

    def get_hidden_load_penalty(self, neighborhood_signals: Dict[str, Union[float, bool]], rider_queue: Dict[str, int]) -> float:
        """Estimates hidden kitchen load from local signals."""
        penalty = 0.0
        if float(neighborhood_signals['avg_KPT_nearby']) > 35 * 60:
            penalty += 5 * 60 # +5 mins if area is very busy
        
        if int(rider_queue['rider_density_near_store']) > 5:
            penalty += int(rider_queue['rider_density_near_store']) * 60 # +1 min per rider > 5
        
        return penalty
