import unittest
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from kpt_model import KPTPredictionModel

class TestSignalFusion(unittest.TestCase):
    def setUp(self):
        self.model = KPTPredictionModel()

    def test_fusion_weights(self):
        # 0 = confirmed time.
        signals = {
            'merchant_ready_raw': 100, # Very early tap
            'qr_scan': 300, # Correct timestamp
            'shelf_sensor': 350 # Actual ready
        }
        
        # Shelf (0.95), QR (0.85), Merchant Raw (0.40)
        # Expected = (100*0.4*1.0 + 300*0.85 + 350*0.95) / (0.4 + 0.85 + 0.95)
        # 40 + 255 + 332.5 = 627.5
        # 627.5 / 2.2 = 285.22
        corrected_time = self.model.fuse_signals(signals, merchant_bias_score=1.0)
        self.assertAlmostEqual(corrected_time, 285.22, places=1)

    def test_downweighted_merchant(self):
        signals = {
            'merchant_ready_raw': 100,
            'shelf_sensor': 350
        }
        # bias score 0.1 means raw_ready weight is 0.40 * 0.1 = 0.04
        # (100*0.04 + 350*0.95) / (0.04+0.95) = (4 + 332.5) / 0.99 = 339.89
        corrected_time = self.model.fuse_signals(signals, merchant_bias_score=0.1)
        self.assertAlmostEqual(corrected_time, 339.89, places=1)

    def test_no_signals(self):
        corrected_time = self.model.fuse_signals({})
        self.assertIsNone(corrected_time)

if __name__ == '__main__':
    unittest.main()
