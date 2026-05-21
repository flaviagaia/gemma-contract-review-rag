from __future__ import annotations

import unittest

from src.data_factory import load_sample_contracts
from src.pipeline import ContractReviewInput, ContractReviewPipeline
from src.risk_logic import assess_clause, infer_clause_type


class ContractReviewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.pipeline = ContractReviewPipeline()

    def test_clause_type_inference(self) -> None:
        clause_type = infer_clause_type(
            "The agreement renews automatically every year unless a party gives 90 days notice."
        )
        self.assertEqual(clause_type, "auto_renewal")

    def test_high_risk_termination_detection(self) -> None:
        review = assess_clause(
            "Customer may terminate this Agreement for convenience upon thirty (30) days' written notice. "
            "Vendor shall have no corresponding termination right."
        )
        self.assertEqual(review.clause_type, "termination_for_convenience")
        self.assertEqual(review.risk_level, "high")

    def test_pipeline_returns_review_memo(self) -> None:
        sample_contract = load_sample_contracts()[0]
        result = self.pipeline.review_contract(
            ContractReviewInput(
                contract_title=sample_contract["title"],
                contract_text=sample_contract["text"],
                top_k=4,
            )
        )
        self.assertIn("review_memo", result)
        self.assertTrue(result["review_required"])
        self.assertGreaterEqual(result["segment_count"], 4)
        self.assertGreater(len(result["clause_reviews"]), 0)

    def test_retrieval_evaluation_is_strong_on_curated_sample(self) -> None:
        evaluation = self.pipeline.evaluate_retrieval()
        self.assertGreaterEqual(evaluation["top1_clause_type_accuracy"], 0.75)


if __name__ == "__main__":
    unittest.main()
