from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class GemmaGeneration:
    output_text: str
    runtime_mode: str


class GemmaAdapter:
    def __init__(self) -> None:
        self.model_id = os.getenv("GEMMA_MODEL_ID", "").strip()
        self.available = False
        self._pipeline = None
        if not self.model_id:
            return
        try:
            from transformers import pipeline

            self._pipeline = pipeline(
                "text-generation",
                model=self.model_id,
                tokenizer=self.model_id,
                trust_remote_code=True,
            )
            self.available = True
        except Exception:
            self.available = False
            self._pipeline = None

    def generate(self, prompt: str) -> GemmaGeneration:
        if not self.available or self._pipeline is None:
            raise RuntimeError("Gemma runtime is not available in this environment.")
        result = self._pipeline(
            prompt,
            max_new_tokens=220,
            do_sample=False,
            temperature=0.1,
            return_full_text=False,
        )
        text = result[0]["generated_text"].strip()
        return GemmaGeneration(output_text=text, runtime_mode=f"gemma_transformers:{self.model_id}")
