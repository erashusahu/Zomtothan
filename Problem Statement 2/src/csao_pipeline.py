import sys
import os
from typing import Dict, List, Any
import time

from context_builder import SessionContextBuilder
from candidate_recall import CandidateRecallEngine
from hard_filters import HardConstraintFilter
from mt_bst_ranker import MT_BST_Ranker
from revenue_reranker import RevenueReRanker
from bandit_exploration import BanditExploration
from business_rules import BusinessRules

class CSAOPipeline:
    def __init__(self) -> None:
        self.context = SessionContextBuilder()
        self.recall = CandidateRecallEngine()
        self.filters = HardConstraintFilter()
        self.ranker = MT_BST_Ranker()
        self.revenue = RevenueReRanker()
        self.bandit = BanditExploration()
        self.rules = BusinessRules()

    def process_add_to_cart_event(self, user_id: str, current_cart: List[str]) -> List[Dict[str, Any]]:
        print(f"--- Processing Cart Add Event for User {user_id} ---")
        
        t0 = time.time()
        
        # T+15ms - Hydration
        user_dna = self.context.fetch_user_dna(user_id)
        cart_context = self.context.build_cart_context(current_cart)
        t_hydration = time.time() - t0
        print(f"[T+{(t_hydration)*1000:.0f}ms] User Hydrated (price_tier={user_dna.get('price_tier')})")
        
        # T+40ms - Candidate Recall
        candidates = self.recall.retrieve(current_cart, cart_context, user_dna)
        t_recall = time.time() - t0
        print(f"[T+{(t_recall)*1000:.0f}ms] Candidate Recall (Retrieved: {len(candidates)})")

        # T+50ms - Hard Filters
        valid_candidates = self.filters.filter_candidates(candidates, current_cart, user_dna)
        t_filters = time.time() - t0
        print(f"[T+{(t_filters)*1000:.0f}ms] Hard Filters Applied (Remaining: {len(valid_candidates)})")

        # Fallback handling (Ensure we have 80 to show MT-BST performance limit)
        if len(valid_candidates) < 80:
             valid_candidates.extend([f"Fallback_Item_{i}" for i in range(80 - len(valid_candidates))])
             valid_candidates = valid_candidates[:80] # clamp to 80
        
        # T+140ms - MT-BST Scoring
        scored_items = self.ranker.score_candidates(valid_candidates, cart_context, user_dna)
        t_mtbst = time.time() - t0
        print(f"[T+{(t_mtbst)*1000:.0f}ms] MT-BST Transformer Inference Complete on {len(scored_items)} items")

        # T+160ms - Revenue Re-rank
        reranked_items = self.revenue.rerank(scored_items, user_dna)
        t_revenue = time.time() - t0
        print(f"[T+{(t_revenue)*1000:.0f}ms] Revenue Re-ranking (Beta applied based on segment)")

        # T+175ms - Bandit Exploration
        bandit_ranked = self.bandit.apply_exploration(reranked_items)
        t_bandit = time.time() - t0
        print(f"[T+{(t_bandit)*1000:.0f}ms] LinUCB Contextual Bandit Exploration Added")

        # T+190ms - Business Rules
        final_top_8 = self.rules.apply_guardrails(bandit_ranked)
        t_rules = time.time() - t0
        print(f"[T+{(t_rules)*1000:.0f}ms] Business Rule Guardrails Ensured (>= 1 drink, diversity)")
        
        print("\n--- Final Top 8 Recommendations Served to UI ---")
        for i, item in enumerate(final_top_8):
             print(f"{i+1}. {item['item_id']} | Price: ${item['raw_price']:.2f} | Score: {item.get('revenue_score', 0):.3f}")

        return final_top_8


if __name__ == "__main__":
    pipeline = CSAOPipeline()
    
    # Simulate an add-to-cart event from standard cart
    sample_cart = ["Mains_Pizza", "Desserts_IceCream"]
    
    # Ensure our paths allow importing the src modules correctly if run from anywhere
    pipeline.process_add_to_cart_event("U1", sample_cart)
