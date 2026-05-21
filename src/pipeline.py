from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.data_factory import (
    PROCESSED_DIR,
    PUBLIC_DATASET_REFERENCE,
    ensure_directories,
    load_clause_library,
    load_evaluation_cases,
    load_knowledge_documents,
    materialize_public_dataset_reference,
)
from src.generation import generate_review_memo
from src.retrieval import HybridRetriever
from src.risk_logic import assess_clause, infer_clause_type


@dataclass
class ContractReviewInput:
    contract_title: str
    contract_text: str
    top_k: int = 5


class ContractReviewPipeline:
    def __init__(self) -> None:
        materialize_public_dataset_reference()
        self.clause_library = load_clause_library()
        self.knowledge_documents = load_knowledge_documents()
        self.retriever = HybridRetriever(self.clause_library, self.knowledge_documents)

    @staticmethod
    def segment_contract(contract_text: str) -> list[str]:
        chunks = [chunk.strip() for chunk in re.split(r"\n\s*\n", contract_text) if chunk.strip()]
        if chunks:
            return chunks
        return [line.strip() for line in contract_text.splitlines() if line.strip()]

    def review_contract(self, payload: ContractReviewInput) -> dict[str, Any]:
        segments = self.segment_contract(payload.contract_text)
        clause_reviews: list[dict[str, Any]] = []
        evidence: list[dict[str, Any]] = []

        for segment in segments:
            inferred_type = infer_clause_type(segment)
            review = assess_clause(segment, inferred_type)
            hits = self.retriever.search(segment, top_k=payload.top_k)
            clause_reviews.append(
                {
                    "clause_text": review.clause_text,
                    "clause_type": review.clause_type,
                    "risk_level": review.risk_level,
                    "issue": review.issue,
                    "rationale": review.rationale,
                    "top_match_id": hits[0].record_id if hits else None,
                    "top_match_score": hits[0].score if hits else 0.0,
                }
            )
            for hit in hits[:2]:
                summary_text = hit.payload.get("text", hit.payload.get("risk_reason", hit.payload.get("title", "")))
                evidence.append(
                    {
                        "segment_excerpt": segment[:160],
                        "record_id": hit.record_id,
                        "record_type": hit.record_type,
                        "score": hit.score,
                        "summary": summary_text[:200],
                    }
                )

        generated = generate_review_memo(payload.contract_title, clause_reviews, evidence)
        highest_risk = "high" if any(r["risk_level"] == "high" for r in clause_reviews) else "medium" if any(r["risk_level"] == "medium" for r in clause_reviews) else "low"
        best_similarity = max((item["score"] for item in evidence), default=0.0)

        return {
            "dataset_source": PUBLIC_DATASET_REFERENCE["dataset_name"],
            "recommended_public_dataset": PUBLIC_DATASET_REFERENCE["recommended_public_dataset"]["name"],
            "contract_title": payload.contract_title,
            "segment_count": len(segments),
            "clause_library_size": len(self.clause_library),
            "knowledge_doc_count": len(self.knowledge_documents),
            "overall_risk": highest_risk,
            "best_similarity": round(best_similarity, 4),
            "runtime_mode": generated["runtime_mode"],
            "prompt_mode": generated["prompt_mode"],
            "review_memo": generated["review_memo"],
            "clause_reviews": clause_reviews,
            "evidence": evidence[: min(len(evidence), 8)],
            "review_required": True,
            "disclaimer": "AI-assisted output for lawyer review only. Not legal advice.",
        }

    def evaluate_retrieval(self) -> dict[str, Any]:
        cases = load_evaluation_cases()
        correct = 0
        outputs: list[dict[str, Any]] = []
        for case in cases:
            hits = self.retriever.search(case["text"], top_k=1)
            predicted = None
            if hits and hits[0].record_type == "clause_example":
                predicted = hits[0].payload["clause_type"]
            outputs.append(
                {
                    "query_id": case["query_id"],
                    "expected_clause_type": case["expected_clause_type"],
                    "predicted_clause_type": predicted,
                    "top_score": hits[0].score if hits else 0.0,
                }
            )
            if predicted == case["expected_clause_type"]:
                correct += 1
        top1_accuracy = correct / len(cases) if cases else 0.0
        return {
            "evaluation_case_count": len(cases),
            "top1_clause_type_accuracy": round(top1_accuracy, 4),
            "cases": outputs,
        }


def persist_report(report: dict[str, Any]) -> Path:
    ensure_directories()
    path = PROCESSED_DIR / "contract_review_report.json"
    path.write_text(json.dumps(report, indent=2, ensure_ascii=True) + "\n")
    return path
