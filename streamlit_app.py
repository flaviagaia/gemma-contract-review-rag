from __future__ import annotations

import streamlit as st

from src.data_factory import load_sample_contracts
from src.pipeline import ContractReviewInput, ContractReviewPipeline


st.set_page_config(page_title="Gemma Contract Review RAG", layout="wide")

pipeline = ContractReviewPipeline()
samples = {contract["title"]: contract for contract in load_sample_contracts()}

st.title("Gemma Contract Review RAG")
st.caption(
    "AI-assisted contract review with a Gemma-ready generation layer, retrieval over CUAD-style clause examples, and a portfolio-safe local sample."
)

selected_title = st.sidebar.selectbox("Sample contract", list(samples.keys()))
default_text = samples[selected_title]["text"]

with st.form("review-form"):
    contract_title = st.text_input("Contract title", value=selected_title)
    contract_text = st.text_area("Contract text", value=default_text, height=320)
    top_k = st.slider("Top-k retrieval", min_value=1, max_value=8, value=4)
    submitted = st.form_submit_button("Generate review memo")

if submitted:
    result = pipeline.review_contract(
        ContractReviewInput(contract_title=contract_title, contract_text=contract_text, top_k=top_k)
    )
    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("Overall risk", result["overall_risk"].upper())
    metric2.metric("Best similarity", f"{result['best_similarity']:.4f}")
    metric3.metric("Runtime", result["runtime_mode"])

    st.subheader("Draft review memo")
    st.info(result["review_memo"])

    st.subheader("Clause findings")
    for item in result["clause_reviews"]:
        st.markdown(
            f"**{item['clause_type']}** | risk=`{item['risk_level']}` | issue={item['issue']}  \n"
            f"{item['rationale']}"
        )

    st.subheader("Retrieved evidence")
    for item in result["evidence"]:
        st.write(
            {
                "record_id": item["record_id"],
                "record_type": item["record_type"],
                "score": item["score"],
                "summary": item["summary"],
            }
        )

    st.warning(result["disclaimer"])
