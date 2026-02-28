from typing import Dict

class DispatchOptimizer:
    def __init__(self) -> None:
        pass

    def calculate_dispatch_timing(self, order_confirmed_time: float, predicted_kpt: float, estimated_rider_travel_time: float) -> Dict[str, float]:
        """
        Calculates when to dispatch rider so they arrive exactly when food is ready.
        predicted_food_ready_time = order_confirmed_time + predicted_kpt
        dispatch_time = predicted_food_ready_time - estimated_rider_travel_time
        """
        predicted_ready_time = order_confirmed_time + predicted_kpt
        dispatch_time = predicted_ready_time - estimated_rider_travel_time
        
        return {
            'predicted_ready_time': predicted_ready_time,
            'optimal_dispatch_time': dispatch_time,
            'customer_eta': predicted_ready_time + estimated_rider_travel_time # simplified ETA
        }
