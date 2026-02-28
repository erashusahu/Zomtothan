import unittest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from revenue_reranker import RevenueReRanker

class TestRevenueReRanker(unittest.TestCase):
    def setUp(self):
        self.reranker = RevenueReRanker()

    def test_beta_weightings(self):
        # Same items, different user tiers
        scored_items_premium = [{"item_id": "I1", "p_add": 0.5, "delta_aov_norm": 2.0}]
        scored_items_budget = [{"item_id": "I1", "p_add": 0.5, "delta_aov_norm": 2.0}]
        
        # Premium beta = 0.35 -> Score = 0.5 * (1 + 0.35 * 2) = 0.5 * 1.7 = 0.85
        res_prem = self.reranker.rerank(scored_items_premium, {"price_tier": "Premium"})
        self.assertAlmostEqual(res_prem[0]["revenue_score"], 0.85)

        # Budget beta = 0.08 -> Score = 0.5 * (1 + 0.08 * 2) = 0.5 * 1.16 = 0.58
        res_budg = self.reranker.rerank(scored_items_budget, {"price_tier": "Budget"})
        self.assertAlmostEqual(res_budg[0]["revenue_score"], 0.58)

if __name__ == '__main__':
    unittest.main()
