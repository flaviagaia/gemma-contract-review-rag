from __future__ import annotations

import re
from dataclasses import dataclass


CLAUSE_TYPE_KEYWORDS = {
    "change_of_control": ["change of control", "consent", "assigned", "assignment"],
    "auto_renewal": ["automatically renew", "renew", "non-renewal", "term"],
    "limitation_of_liability": ["liability", "damages", "aggregate liability", "fees paid"],
    "termination_for_convenience": ["terminate", "termination", "for convenience", "written notice"],
    "confidentiality": ["confidential", "confidentiality", "disclose", "reasonable care"],
    "assignment": ["assign", "assignment", "affiliate", "successor"],
    "indemnity": ["indemnify", "defend", "hold harmless", "third-party claim"],
    "governing_law": ["governed by", "laws of", "governing law"],
}


@dataclass
class ClauseReview:
    clause_text: str
    clause_type: str
    risk_level: str
    issue: str
    rationale: str


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def infer_clause_type(text: str) -> str:
    normalized = normalize_text(text)
    best_type = "general"
    best_score = 0
    for clause_type, keywords in CLAUSE_TYPE_KEYWORDS.items():
        score = sum(1 for keyword in keywords if keyword in normalized)
        if score > best_score:
            best_score = score
            best_type = clause_type
    return best_type


def assess_clause(text: str, clause_type: str | None = None) -> ClauseReview:
    clause_type = clause_type or infer_clause_type(text)
    normalized = normalize_text(text)

    if clause_type == "change_of_control":
        if "consent" in normalized and "sole discretion" in normalized:
            return ClauseReview(text, clause_type, "high", "Counterparty approval blocker", "Change-of-control assignment requires discretionary consent.")
        return ClauseReview(text, clause_type, "medium", "Transfer control restriction", "Change-of-control clause should be checked for notice and consent mechanics.")

    if clause_type == "auto_renewal":
        if "ninety (90) days" in normalized or "90 days" in normalized:
            return ClauseReview(text, clause_type, "medium", "Renewal notice tracking", "Auto-renewal creates operational deadline risk even with a defined notice period.")
        return ClauseReview(text, clause_type, "high", "Open-ended renewal risk", "Auto-renewal appears without a clear notice safeguard.")

    if clause_type == "termination_for_convenience":
        if "no corresponding termination right" in normalized or ("customer may terminate" in normalized and "vendor shall have no" in normalized):
            return ClauseReview(text, clause_type, "high", "One-sided exit right", "Customer holds unilateral convenience termination right.")
        return ClauseReview(text, clause_type, "medium", "Termination flexibility", "Convenience termination should be checked for symmetry and notice period.")

    if clause_type == "assignment":
        if "without customer consent" in normalized or "without consent" in normalized:
            return ClauseReview(text, clause_type, "medium", "Broad transfer flexibility", "Assignment to affiliates or successors is permitted without counterparty approval.")
        return ClauseReview(text, clause_type, "low", "Assignment clause present", "Assignment wording appears more balanced.")

    if clause_type == "limitation_of_liability":
        if "shall not exceed fees paid" in normalized:
            return ClauseReview(text, clause_type, "low", "Defined liability cap", "Liability cap is explicit and tied to fees paid.")
        return ClauseReview(text, clause_type, "medium", "Cap review required", "Liability language should be checked for missing cap or broad carve-outs.")

    if clause_type == "indemnity":
        return ClauseReview(text, clause_type, "medium", "Indemnity scope review", "Check whether indemnity is one-sided, capped, and operationally feasible.")

    if clause_type == "confidentiality":
        return ClauseReview(text, clause_type, "low", "Standard confidentiality", "Confidentiality wording appears conventional.")

    if clause_type == "governing_law":
        return ClauseReview(text, clause_type, "low", "Jurisdiction selection", "Governing law is present and should be assessed for venue alignment.")

    return ClauseReview(text, clause_type, "medium", "Manual legal review recommended", "Clause does not map cleanly to the supported taxonomy.")
