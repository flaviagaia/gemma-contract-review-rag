from __future__ import annotations

from typing import Any

from src.gemma_adapter import GemmaAdapter


def build_prompt(contract_title: str, clause_reviews: list[dict[str, Any]], evidence: list[dict[str, Any]]) -> str:
    review_lines = []
    for review in clause_reviews:
        review_lines.append(
            f"- clause_type={review['clause_type']}; risk_level={review['risk_level']}; issue={review['issue']}; rationale={review['rationale']}"
        )
    evidence_lines = []
    for item in evidence[:5]:
        evidence_lines.append(f"- [{item['record_type']}] {item['record_id']}: {item['summary']}")
    return (
        "You are a contract review assistant. Draft a concise review memo for a lawyer. "
        "Do not provide legal advice. Summarize only the contract risks supported by the evidence.\n\n"
        f"Contract title: {contract_title}\n"
        "Clause review signals:\n"
        + "\n".join(review_lines)
        + "\n\nEvidence:\n"
        + "\n".join(evidence_lines)
        + "\n\nReturn a short memo with: overall risk, top issues, and recommended human follow-up."
    )


def fallback_memo(contract_title: str, clause_reviews: list[dict[str, Any]]) -> str:
    high = [review for review in clause_reviews if review["risk_level"] == "high"]
    medium = [review for review in clause_reviews if review["risk_level"] == "medium"]
    low = [review for review in clause_reviews if review["risk_level"] == "low"]
    overall = "high" if high else "medium" if medium else "low"
    key_reviews = (high + medium + low)[:3]
    bullets = "; ".join(f"{review['clause_type']}: {review['issue']}" for review in key_reviews) or "No notable clause issues were extracted."
    follow_up = ", ".join(sorted({review["clause_type"] for review in high + medium})) or "general clause consistency"
    return (
        f"Draft review memo for '{contract_title}': overall contract review risk is {overall}. "
        f"Primary flagged items: {bullets}. Recommended human follow-up: review {follow_up} and confirm commercial acceptability before approval."
    )


def generate_review_memo(
    contract_title: str,
    clause_reviews: list[dict[str, Any]],
    evidence: list[dict[str, Any]],
) -> dict[str, str]:
    prompt = build_prompt(contract_title, clause_reviews, evidence)
    adapter = GemmaAdapter()
    if adapter.available:
        generated = adapter.generate(prompt)
        return {
            "review_memo": generated.output_text,
            "runtime_mode": generated.runtime_mode,
            "prompt_mode": "gemma_generation",
        }
    return {
        "review_memo": fallback_memo(contract_title, clause_reviews),
        "runtime_mode": "fallback_rule_guided_drafting",
        "prompt_mode": "gemma_ready_prompt_template",
    }
