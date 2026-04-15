import asyncio
from pathlib import Path
import time

import streamlit as st
import inngest
from dotenv import load_dotenv
import os
import requests

load_dotenv()

st.set_page_config(page_title="RAG Ingest PDF", page_icon="📄", layout="centered")


# ✅ SAFE ASYNC RUNNER (FIX)
def run_async(coro):
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop.run_until_complete(coro)
    finally:
        loop.close()


# ---------------- INNGEST CLIENT ---------------- #

@st.cache_resource
def get_inngest_client() -> inngest.Inngest:
    return inngest.Inngest(
        app_id="rag_app",
        is_production=False,
        event_key="test",
        base_url="http://127.0.0.1:8288",
    )


# ---------------- FILE SAVE ---------------- #

def save_uploaded_pdf(file) -> Path:
    uploads_dir = Path("uploads")
    uploads_dir.mkdir(parents=True, exist_ok=True)
    file_path = uploads_dir / file.name
    file_path.write_bytes(file.getbuffer())
    return file_path


# ---------------- INGEST ---------------- #

async def send_rag_ingest_event(pdf_path: Path):
    client = get_inngest_client()
    await client.send(
        inngest.Event(
            name="rag/ingest_pdf",
            data={
                "pdf_path": str(pdf_path.resolve()),
                "source_id": pdf_path.name,
            },
        )
    )


st.title("Upload a PDF to Ingest")
uploaded = st.file_uploader("Choose a PDF", type=["pdf"])

if uploaded is not None:
    with st.spinner("Uploading and triggering ingestion..."):
        path = save_uploaded_pdf(uploaded)

        # ✅ FIXED
        run_async(send_rag_ingest_event(path))

        time.sleep(0.3)

    st.success(f"Triggered ingestion for: {path.name}")


# ---------------- QUERY ---------------- #

st.divider()
st.title("Ask a question about your PDFs")


async def send_rag_query_event(question: str, top_k: int):
    client = get_inngest_client()
    result = await client.send(
        inngest.Event(
            name="rag/query_pdf_ai",
            data={
                "question": question,
                "top_k": top_k,
            },
        )
    )
    return result.ids[0]


def _inngest_api_base():
    return os.getenv("INNGEST_API_BASE", "http://127.0.0.1:8288/v1")


def fetch_runs(event_id: str):
    url = f"{_inngest_api_base()}/events/{event_id}/runs"
    resp = requests.get(url)
    resp.raise_for_status()
    return resp.json().get("data", [])


def wait_for_run_output(event_id: str):
    start = time.time()

    while True:
        runs = fetch_runs(event_id)

        if runs:
            run = runs[0]
            status = run.get("status")

            if status in ("Completed", "Succeeded", "Success"):
                return run.get("output") or {}

            if status in ("Failed", "Cancelled"):
                raise RuntimeError(f"Run failed: {status}")

        if time.time() - start > 120:
            raise TimeoutError("Timeout waiting for result")

        time.sleep(0.5)


# ---------------- UI ---------------- #

with st.form("rag_query_form"):
    question = st.text_input("Your question")
    top_k = st.number_input("Chunks", min_value=1, max_value=20, value=5)
    submitted = st.form_submit_button("Ask")

    if submitted and question.strip():
        with st.spinner("Generating answer..."):

            # ✅ FIXED
            event_id = run_async(
                send_rag_query_event(question.strip(), int(top_k))
            )

            output = wait_for_run_output(event_id)

        st.subheader("Answer")
        st.write(output.get("answer", ""))

        if output.get("sources"):
            st.caption("Sources")
            for s in output["sources"]:
                st.write(f"- {s}")