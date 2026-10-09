"""Streamlit user interface for uploading financial PDFs and asking questions."""

import requests
import streamlit as st

from app.config import API_BASE_URL

st.set_page_config(page_title="Financial PDF Q&A", page_icon="📄", layout="wide")
st.title("Financial PDF Q&A")
st.caption(
    "Upload a financial report, then ask questions answered from its pages."
)


def get_documents() -> list[dict]:
    """Fetch indexed documents from the backend and show network errors."""
    try:
        response = requests.get(f"{API_BASE_URL}/documents", timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        st.error(f"Could not reach the API at {API_BASE_URL}: {error}")
        return []


with st.sidebar:
    st.header("Add a financial PDF")
    uploaded_file = st.file_uploader("Choose a PDF", type=["pdf"])
    if st.button("Upload and index", disabled=uploaded_file is None):
        with st.spinner("Reading pages and indexing the document..."):
            try:
                response = requests.post(
                    f"{API_BASE_URL}/upload",
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            "application/pdf",
                        )
                    },
                    timeout=180,
                )
                response.raise_for_status()
                document = response.json()
                st.success(
                    f"Indexed {document['filename']} "
                    f"({document['page_count']} pages, {document['chunk_count']} chunks)."
                )
            except requests.RequestException as error:
                detail = error.response.text if error.response is not None else str(error)
                st.error(f"Upload failed: {detail}")

st.subheader("Ask a question")
documents = get_documents()
document_options = {"All documents": None}
document_options.update(
    {
        f"{document['filename']} ({document['page_count']} pages)": document["id"]
        for document in documents
    }
)
selected_label = st.selectbox("Search in", list(document_options))
question = st.text_area(
    "Question",
    placeholder="For example: How did revenue change compared with the prior year?",
)
if st.button("Get answer", type="primary", disabled=not question.strip()):
    with st.spinner("Finding relevant passages and preparing an answer..."):
        try:
            response = requests.post(
                f"{API_BASE_URL}/query",
                json={
                    "question": question.strip(),
                    "document_id": document_options[selected_label],
                    "top_k": 5,
                },
                timeout=120,
            )
            response.raise_for_status()
            result = response.json()
            st.markdown("### Answer")
            st.write(result["answer"])
            with st.expander("Retrieved source passages"):
                for source in result["sources"]:
                    st.markdown(
                        f"**{source['filename']} — page {source['page_number']}** "
                        f"(relevance {source['score']})"
                    )
                    st.write(source["content"])
        except requests.RequestException as error:
            detail = error.response.text if error.response is not None else str(error)
            st.error(f"Question failed: {detail}")

if documents:
    with st.expander("Indexed documents"):
        for document in documents:
            st.write(
                f"- {document['filename']} — {document['page_count']} pages, "
                f"{document['chunk_count']} chunks"
            )
else:
    st.info("Upload a PDF in the sidebar to begin.")
