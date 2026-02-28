import sys
import os
from typing import Dict, Optional

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import time
from data_sources import MockDataGenerator
from signal_reliability import SignalReliabilityEngine
from feature_store import FeatureStore
from kpt_model import KPTPredictionModel
from dispatch_optimizer import DispatchOptimizer

def run_simulation(merchant_id: str = "REST_123") -> None:
    print("--- KPT Signal Fusion Pipeline Simulation ---")
    
    # Initialize components
    data_gen = MockDataGenerator()
    rel_engine = SignalReliabilityEngine()
    f_store = FeatureStore()
    model = KPTPredictionModel()
    optimizer = DispatchOptimizer()

    # Pre-populate some history for the merchant (e.g. they mark early by 3 minutes on average)
    f_store.set_merchant_historical_bias(merchant_id, -180.0) 

    # 1. Order Confirmation
    order_confirmed_time = time.time() - 1000.0 # Order placed ~16 mins ago
    items = data_gen.get_order_items()
    complexity_score = f_store.calculate_order_complexity_score(items)
    
    # 2. Early signals
    behavior = data_gen.get_merchant_behavior()
    neighborhood = data_gen.get_neighborhood_signals()
    queue = data_gen.get_rider_queue()

    # Calculate penalties
    load_penalty = rel_engine.detect_kitchen_overload(behavior)
    hidden_penalty = f_store.get_hidden_load_penalty(neighborhood, queue)
    total_penalty = load_penalty + hidden_penalty

    # Early baseline prediction (No live readiness signals yet)
    early_kpt = model.predict_kpt(order_confirmed_time, None, complexity_score, total_penalty)

    print(f"Order Items: {items}")
    print(f"Complexity Score: {complexity_score}")
    print(f"Penalties (Overload + Hidden): {total_penalty} seconds")
    print(f"[PRE-READY] Estimated KPT: {early_kpt/60:.2f} mins")

    # 3. Simulate getting actual signals
    # Merchant clicks ready very early (simulated historical bias)
    merchant_bias_history = f_store.get_merchant_historical_bias(merchant_id)
    raw_ready_mark = order_confirmed_time + early_kpt + merchant_bias_history 
    
    qr_scan_time = early_kpt + order_confirmed_time - 60.0 # Scans 1 minute before true ready
    shelf_sensor_time = early_kpt + order_confirmed_time # True ready

    signals: Dict[str, Optional[float]] = {
        'merchant_ready_raw': raw_ready_mark,
        'qr_scan': qr_scan_time,
        'shelf_sensor': shelf_sensor_time
    }

    # Transform bias into a score [0, 1] where 0 is high bias, 1 is no bias
    bias_seconds_abs = abs(merchant_bias_history)
    bias_score = max(0.1, 1.0 - (bias_seconds_abs / 600.0)) # penalize up to 10 mins

    print(f"Historical Merchant Bias: {merchant_bias_history/60:.2f} mins (Bias Score: {bias_score:.2f})")

    # 4. Fuse Signals
    fused_ready_time = model.fuse_signals(signals, merchant_bias_score=bias_score)
    final_kpt = (fused_ready_time - order_confirmed_time) if fused_ready_time is not None else early_kpt
    
    # Baseline comparison (What would happen if we just trusted the tap)
    baseline_kpt = (raw_ready_mark - order_confirmed_time)
    
    # 5. Dispatch
    eval = optimizer.calculate_dispatch_timing(order_confirmed_time, final_kpt, estimated_rider_travel_time=300.0)

    print("--- Results ---")
    print(f"Baseline KPT (Merchant Tap Only): {baseline_kpt/60:.2f} mins")
    print(f"Corrected KPT (Signal Fusion):  {final_kpt/60:.2f} mins")
    print(f"True Ready KPT (Shelf Sensor):  {(shelf_sensor_time - order_confirmed_time)/60:.2f} mins")
    
    wait_time_baseline = early_kpt/60 - baseline_kpt/60 # If rider dispatched on tap
    wait_time_fusion = early_kpt/60 - final_kpt/60 # If rider dispatched on fusion

    print(f"Signal Fusion corrected an error of {abs(baseline_kpt - final_kpt)/60:.2f} mins")

if __name__ == "__main__":
    run_simulation()
