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
        response = requests.post(
            f"{API_URL}/documents",
            files={"file": (uploaded.name, uploaded.getvalue(), uploaded.type)},
            timeout=30,
        )
        if response.ok:
            st.success(f"Indexed {uploaded.name}")
        else:
            st.error(response.text)

question = st.text_input("Ask a question about indexed documents")
if st.button("Ask") and question.strip():
    response = requests.post(f"{API_URL}/ask", json={"question": question}, timeout=30)
    if response.ok:
        payload = response.json()
        st.subheader(payload["state"].title())
        st.write(payload["text"])
        st.json({"diagnostics": payload["diagnostics"], "citations": payload["citations"]})
        with st.expander("Evidence graph"):
            st.json(payload["graph"])
    else:
        st.error(response.text)
