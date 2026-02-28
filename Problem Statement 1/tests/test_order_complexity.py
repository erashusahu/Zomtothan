import unittest
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from feature_store import FeatureStore

class TestOrderComplexity(unittest.TestCase):
    def setUp(self):
        self.f_store = FeatureStore()

    def test_single_beverage(self):
        self.assertEqual(self.f_store.calculate_order_complexity_score(['beverage']), 1)

    def test_mixed_order(self):
        items = ['beverage', 'assembled', 'baked']
        # 1 + 4 + 6 = 11
        self.assertEqual(self.f_store.calculate_order_complexity_score(items), 11)

    def test_slow_cook(self):
        self.assertEqual(self.f_store.calculate_order_complexity_score(['slow_cook', 'slow_cook']), 16)

    def test_unknown_item(self):
         # Default is 2 in calculate_order_complexity_score
         self.assertEqual(self.f_store.calculate_order_complexity_score(['unknown_thing']), 2)

if __name__ == '__main__':
    unittest.main()
