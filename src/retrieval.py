from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass
class RetrievalHit:
    record_id: str
    record_type: str
    score: float
    payload: dict[str, Any]


class HybridRetriever:
    def __init__(self, clause_library: list[dict[str, Any]], knowledge_docs: list[dict[str, Any]]) -> None:
        self.records: list[dict[str, Any]] = []
        for clause in clause_library:
            self.records.append(
                {
                    "record_id": clause["clause_id"],
                    "record_type": "clause_example",
                    "text": clause["text"],
                    "payload": clause,
                }
            )
        for doc in knowledge_docs:
            self.records.append(
                {
                    "record_id": doc["doc_id"],
                    "record_type": "knowledge_note",
                    "text": doc["title"] + " " + doc["text"],
                    "payload": doc,
                }
            )
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(record["text"] for record in self.records)

    def search(self, query: str, top_k: int = 5) -> list[RetrievalHit]:
        query_vector = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self.matrix)[0]
        ranked_indices = sorted(range(len(similarities)), key=lambda idx: similarities[idx], reverse=True)[:top_k]
        hits: list[RetrievalHit] = []
        for idx in ranked_indices:
            record = self.records[idx]
            hits.append(
                RetrievalHit(
                    record_id=record["record_id"],
                    record_type=record["record_type"],
                    score=round(float(similarities[idx]), 4),
                    payload=record["payload"],
                )
            )
        return hits
