import unittest
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from signal_reliability import SignalReliabilityEngine

class TestMerchantBias(unittest.TestCase):
    def setUp(self):
        self.engine = SignalReliabilityEngine()

    def test_calculate_bias(self):
        # telemetry: pickup_time, ready_mark
        self.engine.record_telemetry("M1", {'pickup_time': 500, 'ready_mark': 400}) # bias = 100
        self.engine.record_telemetry("M1", {'pickup_time': 600, 'ready_mark': 550}) # bias = 50
        
        self.assertEqual(self.engine.calculate_merchant_bias("M1"), 75.0)

    def test_empty_bias(self):
         self.assertEqual(self.engine.calculate_merchant_bias("M2"), 0.0)

    def test_overload_detection(self):
        behavior_spike = {
            'accept_delay_last_10min': True,
            'order_backlog': 15
        }
        penalty = self.engine.detect_kitchen_overload(behavior_spike)
        self.assertEqual(penalty, 180 + 120)

        behavior_normal = {
            'accept_delay_last_10min': False,
            'order_backlog': 5
        }
        penalty_normal = self.engine.detect_kitchen_overload(behavior_normal)
        self.assertEqual(penalty_normal, 0)


if __name__ == '__main__':
    unittest.main()
