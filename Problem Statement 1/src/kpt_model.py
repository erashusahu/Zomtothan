import time
from typing import Dict, Optional

class KPTPredictionModel:
    def __init__(self) -> None:
        # Signal confidences based on the doc
        self.CONFIDENCES: Dict[str, float] = {
            'shelf_sensor': 0.95,
            'rider_pickup': 0.90,
            'qr_scan': 0.85,
            'merchant_behavior': 0.65,
            'merchant_ready_raw': 0.40
        }

    def fuse_signals(self, signals: Dict[str, Optional[float]], merchant_bias_score: float = 1.0) -> Optional[float]:
        """
        Fuses signals to estimate true ready time.
        merchant_bias_score is used to down-weight raw merchant click.
        Ignores None values gracefully.
        """
        weighted_sum = 0.0
        weight_total = 0.0

        # Raw merchant ready click
        merchant_ready = signals.get('merchant_ready_raw')
        if merchant_ready is not None:
            conf = self.CONFIDENCES['merchant_ready_raw'] * merchant_bias_score
            weighted_sum += merchant_ready * conf
            weight_total += conf
        
        # QR scan workflow
        qr_scan = signals.get('qr_scan')
        if qr_scan is not None:
            conf = self.CONFIDENCES['qr_scan']
            weighted_sum += qr_scan * conf
            weight_total += conf

        # Rider Telemetry (as a post-hoc signal or if rider arrived and waiting)
        # If rider dwell time is high and food not ready, penalty applies implicitly in behavior
        
        # Shelf sensor
        shelf_sensor = signals.get('shelf_sensor')
        if shelf_sensor is not None:
            conf = self.CONFIDENCES['shelf_sensor']
            weighted_sum += shelf_sensor * conf
            weight_total += conf

        if weight_total == 0.0:
            return None # No valid signals to fuse!

        corrected_time = weighted_sum / weight_total
        return corrected_time

    def predict_kpt(self, confirmed_time: float, fused_ready_time: Optional[float], 
                    complexity_score: int, penalty_seconds: float) -> float:
        """Calculates expected KPT flooring to complexity, adding penalties."""
        baseline_kpt = float(complexity_score * 60) # 1 score = 1 min
        
        if fused_ready_time is not None:
             # Real-time fusion overrides baseline if confident
            predicted_kpt = (fused_ready_time - confirmed_time) + penalty_seconds
            return max(predicted_kpt, baseline_kpt)
        else:
            # Fallback to complexity + penalties before any ready signals arrive
            return baseline_kpt + penalty_seconds
