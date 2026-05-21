from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"


PUBLIC_DATASET_REFERENCE = {
    "dataset_name": "cuad_style_local_sample",
    "recommended_public_dataset": {
        "name": "Contract Understanding Atticus Dataset (CUAD)",
        "publisher": "The Atticus Project",
        "license": "CC BY 4.0 for the dataset annotations",
        "dataset_url": "https://www.atticusprojectai.org/cuad/",
        "datasheet_url": "https://huggingface.co/datasets/theatticusproject/cuad/resolve/main/CUAD_v1/CUAD%20v1%20ReadMe%20_%20Datasheet/Datasheet_for_Contract_Understanding_Atticus_Dataset_%28CUAD%29_v1.pdf",
        "notes": [
            "CUAD contains 510 commercial contracts and 13,000+ labels across 41 clause types.",
            "The dataset is meant to support legal NLP research and tool development, not replace lawyer review.",
            "This repository does not redistribute CUAD. It uses a local CUAD-style sample for a lightweight portfolio-safe MVP.",
        ],
    },
    "model_reference": {
        "family": "Gemma",
        "recommended_model": "Gemma 4",
        "model_page": "https://deepmind.google/models/gemma/",
        "reason": "Gemma 4 is positioned by Google DeepMind as an open model family for advanced reasoning and agentic workflows.",
    },
}


CLAUSE_LIBRARY = [
    {
        "clause_id": "CL-1001",
        "clause_type": "change_of_control",
        "text": (
            "This Agreement may not be assigned by either party in connection with a change of control "
            "without the prior written consent of the other party, which consent may be withheld in its sole discretion."
        ),
        "risk_level": "high",
        "risk_reason": "Consent right on change of control can block strategic transactions.",
    },
    {
        "clause_id": "CL-1002",
        "clause_type": "auto_renewal",
        "text": (
            "The Initial Term shall automatically renew for successive one-year periods unless either party provides "
            "written notice of non-renewal at least ninety (90) days before the end of the then-current term."
        ),
        "risk_level": "medium",
        "risk_reason": "Auto-renewal requires tracking notice deadlines.",
    },
    {
        "clause_id": "CL-1003",
        "clause_type": "limitation_of_liability",
        "text": (
            "Except for payment obligations and breaches of confidentiality, neither party shall be liable for indirect, "
            "special, incidental, or consequential damages, and each party's aggregate liability shall not exceed fees paid "
            "under this Agreement in the twelve months preceding the claim."
        ),
        "risk_level": "low",
        "risk_reason": "Liability cap is defined and mutual, with standard carve-outs.",
    },
    {
        "clause_id": "CL-1004",
        "clause_type": "termination_for_convenience",
        "text": (
            "Customer may terminate this Agreement for convenience upon thirty (30) days' written notice. "
            "Vendor shall have no corresponding termination right except in the event of uncured material breach."
        ),
        "risk_level": "high",
        "risk_reason": "One-sided termination for convenience creates revenue predictability risk.",
    },
    {
        "clause_id": "CL-1005",
        "clause_type": "confidentiality",
        "text": (
            "Recipient shall protect Confidential Information using at least reasonable care and shall not disclose "
            "such information except to employees and contractors with a need to know who are bound by confidentiality obligations "
            "no less protective than those in this Agreement."
        ),
        "risk_level": "low",
        "risk_reason": "Standard mutual confidentiality framework.",
    },
    {
        "clause_id": "CL-1006",
        "clause_type": "assignment",
        "text": (
            "Vendor may assign this Agreement in whole or in part to any affiliate or successor without Customer consent, "
            "provided Vendor remains responsible for all obligations under this Agreement."
        ),
        "risk_level": "medium",
        "risk_reason": "Broad vendor assignment flexibility may affect counterparty control.",
    },
    {
        "clause_id": "CL-1007",
        "clause_type": "indemnity",
        "text": (
            "Vendor shall indemnify, defend, and hold harmless Customer from any third-party claim alleging that the Services "
            "infringe intellectual property rights, provided Customer promptly notifies Vendor and allows Vendor sole control of the defense."
        ),
        "risk_level": "low",
        "risk_reason": "IP indemnity is present and structured.",
    },
    {
        "clause_id": "CL-1008",
        "clause_type": "governing_law",
        "text": (
            "This Agreement shall be governed by and construed in accordance with the laws of the State of New York, "
            "without regard to conflict-of-laws principles."
        ),
        "risk_level": "low",
        "risk_reason": "Standard governing law clause.",
    },
]


KNOWLEDGE_DOCUMENTS = [
    {
        "doc_id": "KN-1001",
        "title": "Change of control review note",
        "text": (
            "Review whether a change-of-control clause requires counterparty consent, notice, or creates termination rights. "
            "These clauses matter in M&A, financing, and internal reorganization scenarios."
        ),
    },
    {
        "doc_id": "KN-1002",
        "title": "Auto-renewal review note",
        "text": (
            "Auto-renewal clauses should be reviewed for renewal length, notice deadlines, pricing escalators, and whether "
            "termination rights are mutual."
        ),
    },
    {
        "doc_id": "KN-1003",
        "title": "Liability cap review note",
        "text": (
            "Assess whether the liability cap is mutual, whether it is tied to fees paid, and whether key obligations such as "
            "confidentiality, indemnity, or data protection are carved out."
        ),
    },
    {
        "doc_id": "KN-1004",
        "title": "Termination right review note",
        "text": (
            "Termination for convenience should be checked for symmetry, notice period, termination charges, and whether "
            "the clause can materially reduce revenue visibility."
        ),
    },
    {
        "doc_id": "KN-1005",
        "title": "Assignment and delegation note",
        "text": (
            "Assignment clauses are often reviewed for affiliate transfers, successor rights, subcontracting exposure, and whether "
            "consent rights are balanced."
        ),
    },
]


SAMPLE_CONTRACTS = [
    {
        "contract_id": "CT-1001",
        "title": "Enterprise Software Subscription Agreement",
        "text": (
            "1. Confidentiality. Recipient shall protect Confidential Information using at least reasonable care and shall not disclose such information except to employees and contractors with a need to know.\n\n"
            "2. Term and Renewal. The Initial Term shall automatically renew for successive one-year periods unless either party provides written notice of non-renewal at least ninety (90) days before the end of the then-current term.\n\n"
            "3. Termination. Customer may terminate this Agreement for convenience upon thirty (30) days' written notice. Vendor shall have no corresponding termination right except in the event of uncured material breach.\n\n"
            "4. Assignment. Vendor may assign this Agreement in whole or in part to any affiliate or successor without Customer consent, provided Vendor remains responsible for all obligations under this Agreement.\n\n"
            "5. Liability. Except for payment obligations and breaches of confidentiality, neither party shall be liable for indirect damages, and each party's aggregate liability shall not exceed fees paid in the twelve months preceding the claim."
        ),
    },
    {
        "contract_id": "CT-1002",
        "title": "Strategic Services Agreement",
        "text": (
            "1. Change of Control. This Agreement may not be assigned by either party in connection with a change of control without the prior written consent of the other party.\n\n"
            "2. Indemnity. Vendor shall indemnify, defend, and hold harmless Customer from third-party infringement claims.\n\n"
            "3. Governing Law. This Agreement shall be governed by the laws of the State of New York."
        ),
    },
]


EVALUATION_CASES = [
    {
        "query_id": "EV-1001",
        "text": "Agreement renews automatically every year unless a party gives 90 days notice.",
        "expected_clause_type": "auto_renewal",
    },
    {
        "query_id": "EV-1002",
        "text": "Customer can terminate for convenience on 30 days notice but vendor cannot.",
        "expected_clause_type": "termination_for_convenience",
    },
    {
        "query_id": "EV-1003",
        "text": "Either party needs prior written consent before assignment in a change of control.",
        "expected_clause_type": "change_of_control",
    },
    {
        "query_id": "EV-1004",
        "text": "Liability is capped at fees paid and excludes indirect damages.",
        "expected_clause_type": "limitation_of_liability",
    },
]


def ensure_directories() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def _write_json_if_changed(path: Path, payload: dict[str, Any]) -> None:
    rendered = json.dumps(payload, indent=2, ensure_ascii=True) + "\n"
    if path.exists() and path.read_text() == rendered:
        return
    path.write_text(rendered)


def materialize_public_dataset_reference() -> Path:
    ensure_directories()
    path = RAW_DIR / "public_dataset_reference.json"
    _write_json_if_changed(path, PUBLIC_DATASET_REFERENCE)
    return path


def load_clause_library() -> list[dict[str, Any]]:
    materialize_public_dataset_reference()
    return list(CLAUSE_LIBRARY)


def load_knowledge_documents() -> list[dict[str, Any]]:
    materialize_public_dataset_reference()
    return list(KNOWLEDGE_DOCUMENTS)


def load_sample_contracts() -> list[dict[str, Any]]:
    materialize_public_dataset_reference()
    return list(SAMPLE_CONTRACTS)


def load_evaluation_cases() -> list[dict[str, Any]]:
    materialize_public_dataset_reference()
    return list(EVALUATION_CASES)
