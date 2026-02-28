import unittest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from business_rules import BusinessRules

class TestBusinessRules(unittest.TestCase):
    def setUp(self):
        self.rules = BusinessRules()

    def test_drink_enforced(self):
        # Drink_Item_3 is hardcoded to "Drinks" in the business rules meta mock
        ranked_items = [
            {"item_id": "Mains_1", "raw_price": 10.0, "revenue_score": 0.9},
            {"item_id": "Mains_2", "raw_price": 11.0, "revenue_score": 0.8},
            {"item_id": "Sides_1", "raw_price": 5.0, "revenue_score": 0.7},
            {"item_id": "Drink_Item_3", "raw_price": 2.0, "revenue_score": 0.1}, # Ranked very low
            {"item_id": "Sides_2", "raw_price": 4.0, "revenue_score": 0.6},
        ]

        final_8 = self.rules.apply_guardrails(ranked_items)
        
        # Drink should be pulled to the top to satisfy >= 1 drink
        self.assertEqual(final_8[0]["item_id"], "Drink_Item_3")

    def test_diversity_limit(self):
        ranked_items = [
            {"item_id": "ANN_Item_1", "raw_price": 5.0, "revenue_score": 0.9},
            {"item_id": "ANN_Item_1_V2", "raw_price": 6.1, "revenue_score": 0.8},
            {"item_id": "ANN_Item_1_V3", "raw_price": 8.2, "revenue_score": 0.7},
            {"item_id": "ANN_Item_1_V4", "raw_price": 10.3, "revenue_score": 0.6}, # 4th side, should be skipped
            {"item_id": "Drink_Item_3", "raw_price": 2.0, "revenue_score": 0.5},
        ]
        
        # Have to mock the meta to say they are all Sides for this test
        self.rules.item_metadata = {
            "ANN_Item_1": "Sides",
            "ANN_Item_1_V2": "Sides",
            "ANN_Item_1_V3": "Sides",
            "ANN_Item_1_V4": "Sides",
            "Drink_Item_3": "Drinks"
        }

        final_8 = self.rules.apply_guardrails(ranked_items)
        
        # Should have Drink + ONLY 3 Sides
        self.assertEqual(len(final_8), 4)

if __name__ == '__main__':
    unittest.main()
