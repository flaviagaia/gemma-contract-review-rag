from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.pipeline import ContractReviewInput, ContractReviewPipeline


app = FastAPI(title="Gemma Contract Review RAG")
pipeline = ContractReviewPipeline()


class ReviewRequest(BaseModel):
    contract_title: str = Field(min_length=3, max_length=200)
    contract_text: str = Field(min_length=40, max_length=20000)
    top_k: int = Field(default=5, ge=1, le=10)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/review-contract")
def review_contract(payload: ReviewRequest) -> dict:
    return pipeline.review_contract(
        ContractReviewInput(
            contract_title=payload.contract_title,
            contract_text=payload.contract_text,
            top_k=payload.top_k,
        )
    )
