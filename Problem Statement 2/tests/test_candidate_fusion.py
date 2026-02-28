import unittest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from candidate_recall import CandidateRecallEngine

class TestCandidateFusion(unittest.TestCase):
    def setUp(self):
        self.engine = CandidateRecallEngine()

    def test_fusion_dedup_and_limits(self):
        # Even if all sources return items, we clamp to 80 unique
        cart_context = {"missing_flags": {"missing_drink": True, "missing_side": True}}
        user_dna = {"taste_vector": [0]*128}
        
        candidates = self.engine.retrieve(["I1"], cart_context, user_dna)
        
        self.assertLessEqual(len(candidates), 80, "Returned more than 80 candidates")
        self.assertEqual(len(candidates), len(set(candidates)), "Duplicates found in candidate list")

if __name__ == '__main__':
    unittest.main()
