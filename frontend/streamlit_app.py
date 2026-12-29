from __future__ import annotations

import os

import requests
import streamlit as st

API_URL = os.getenv("EVIDENCEGRAPH_API_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="EvidenceGraph RAG", layout="wide")
st.title("EvidenceGraph RAG")
st.caption("Offline-first retrieval with inspectable evidence and bounded computation.")

with st.sidebar:
    st.header("Documents")
    uploaded = st.file_uploader("Upload Markdown or text", type=["md", "txt"])
    if uploaded is not None and st.button("Index document"):
        try:
            response = requests.post(
                f"{API_URL}/documents",
                files={"file": (uploaded.name, uploaded.getvalue(), uploaded.type)},
                timeout=30,
            )
            if response.ok:
                st.success(f"Indexed {uploaded.name}")
            else:
                st.error(response.text)
        except requests.exceptions.RequestException as exc:
            st.error(f"Could not index document: {exc}")

    try:
        response = requests.get(f"{API_URL}/documents", timeout=10)
        if response.ok:
            documents = response.json()
            if not documents:
                st.caption("No documents indexed.")
            for document in documents:
                row, action = st.columns([4, 1])
                row.write(document["name"])
                if action.button("Delete", key=f"delete-{document['id']}"):
                    try:
                        deleted = requests.delete(
                            f"{API_URL}/documents/{document['id']}",
                            timeout=10,
                        )
                        if deleted.ok:
                            st.success(f"Deleted {document['name']}")
                            st.rerun()
                        else:
                            st.error(deleted.text)
                    except requests.exceptions.RequestException as exc:
                        st.error(f"Could not delete document: {exc}")
        else:
            st.error(response.text)
    except requests.exceptions.RequestException as exc:
        st.error(f"Could not load documents: {exc}")

question = st.text_input("Ask a question about indexed documents")
if st.button("Ask") and question.strip():
    try:
        response = requests.post(f"{API_URL}/ask", json={"question": question}, timeout=30)
        if response.ok:
            payload = response.json()
            st.subheader(
                f"Answerability: {payload['answerability_assessment'].replace('_', ' ').title()}"
            )
            st.caption(
                f"Evidence state: {payload['state']} | "
                f"Factual verification: {payload['factual_verification']}"
            )
            st.text(payload["text"])
            if payload["evidence_available"]:
                with st.expander("Retrieved evidence and citations", expanded=True):
                    st.text(payload["evidence_text"])
                    st.json(payload["citations"])
            st.json({"diagnostics": payload["diagnostics"]})
            with st.expander("Evidence graph"):
                st.json(payload["graph"])
        else:
            st.error(response.text)
    except requests.exceptions.RequestException as exc:
        st.error(f"Could not ask EvidenceGraph: {exc}")
