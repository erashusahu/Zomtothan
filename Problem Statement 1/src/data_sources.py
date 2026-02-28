import random
import time
from typing import Dict, List, Optional, Union

class MockDataGenerator:
    @staticmethod
    def get_rider_telemetry() -> Dict[str, float]:
        """Simulates Rider App telemetry."""
        ready_mark = time.time() - random.uniform(0, 600) # Past 0-10 mins
        pickup_time = ready_mark + random.uniform(-120, 600) # Picked up -2 to +10 mins from mark
        dwell_time = random.uniform(0, 15) * 60 # 0 to 15 mins dwell
        return {
            'ready_mark': ready_mark,
            'pickup_time': pickup_time,
            'dwell_time': dwell_time
        }

    @staticmethod
    def get_merchant_behavior() -> Dict[str, Union[float, int, bool]]:
        """Simulates Merchant App interaction patterns."""
        return {
            'order_accept_latency': random.uniform(5, 120), # 5 to 120 seconds
            'interaction_frequency': random.uniform(0.1, 2.0), # taps per minute
            'order_backlog': random.randint(0, 20), # 0-20 orders in queue
            'accept_delay_last_10min': random.choice([True, False, False, False]) # Spike boolean
        }

    @staticmethod
    def get_order_items() -> List[str]:
        """Simulates items in an order to calculate complexity."""
        categories = ['beverage', 'assembled', 'baked', 'slow_cook']
        return [random.choice(categories) for _ in range(random.randint(1, 5))]
    
    @staticmethod
    def get_neighborhood_signals() -> Dict[str, Union[float, bool]]:
        """Simulates area-wide demand signals."""
        return {
            'avg_KPT_nearby': random.uniform(10, 45) * 60, # 10 to 45 mins
            'orders_per_minute_area': random.uniform(0.5, 15.0),
            'event_or_weather_flag': random.choice([True, False, False])
        }

    @staticmethod
    def get_rider_queue() -> Dict[str, int]:
        """Simulates riders waiting outside."""
        return {
            'rider_density_near_store': random.randint(0, 15) # Riders waiting > 3 min
        }
    
    @staticmethod
    def get_shelf_sensor() -> Optional[float]:
        """Simulates IoT shelf sensor if Tier 3."""
        # 0.9 probabilty sensor works
        if random.random() < 0.9:
            return time.time() - random.uniform(0, 120) # Food placed 0-2 mins ago
        return None
    
    @staticmethod
    def get_qr_scan() -> Optional[float]:
        """Simulates scan-to-pack workflow."""
        if random.random() < 0.8:
            return time.time() - random.uniform(30, 180) # Scanned 0.5-3 mins ago
        return None
