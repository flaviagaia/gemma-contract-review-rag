from __future__ import annotations

import json

from src.data_factory import load_sample_contracts
from src.pipeline import ContractReviewInput, ContractReviewPipeline, persist_report


def main() -> None:
    pipeline = ContractReviewPipeline()
    sample_contract = load_sample_contracts()[0]
    report = pipeline.review_contract(
        ContractReviewInput(
            contract_title=sample_contract["title"],
            contract_text=sample_contract["text"],
            top_k=4,
        )
    )
    report["retrieval_evaluation"] = pipeline.evaluate_retrieval()
    path = persist_report(report)
    print(json.dumps({"report_artifact": str(path.relative_to(path.parents[1])), **report["retrieval_evaluation"]}, indent=2))


if __name__ == "__main__":
    main()
