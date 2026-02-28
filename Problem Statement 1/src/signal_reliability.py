from typing import Dict, List, Union

class SignalReliabilityEngine:
    def __init__(self) -> None:
        self.merchant_history: Dict[str, List[float]] = {} # merchant_id -> [list of bias values]

    def record_telemetry(self, merchant_id: str, telemetry: Dict[str, float]) -> None:
        """Records bias based on actual pickup time vs marked ready time."""
        bias = telemetry['pickup_time'] - telemetry['ready_mark']
        if merchant_id not in self.merchant_history:
            self.merchant_history[merchant_id] = []
        self.merchant_history[merchant_id].append(bias)
        # Keep rolling window of last 50 orders
        if len(self.merchant_history[merchant_id]) > 50:
            self.merchant_history[merchant_id].pop(0)

    def calculate_merchant_bias(self, merchant_id: str) -> float:
        """Calculates avg(pickup_time - ready_mark) over rolling window."""
        history = self.merchant_history.get(merchant_id, [])
        if not history:
            return 0.0
        return sum(history) / len(history)

    def detect_kitchen_overload(self, behavior: Dict[str, Union[float, int, bool]]) -> float:
        """Returns a penalty in seconds if kitchen is overloaded."""
        penalty = 0.0
        if behavior['accept_delay_last_10min']:
            penalty += 180.0 # 3 min penalty
        if int(behavior['order_backlog']) > 10:
            penalty += 120.0 # 2 min penalty
        return penalty
