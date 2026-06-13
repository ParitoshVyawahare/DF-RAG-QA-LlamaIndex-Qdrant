# Advanced Document Q&A System

> Production-style RAG pipeline that lets users upload any document and ask natural-language questions about it — answers grounded in the source material, with the retrieved chunks visible for verification.

**Author:** [Paritosh Vyawahare](https://www.linkedin.com/in/paritosh2712)

---

## Why this project

Reading long documents to find one specific answer is one of the most common forms of wasted time in modern work. PDFs, policy documents, research papers, internal handbooks — the information is in there, but searching it manually is slow and search-by-keyword often misses what you actually need.

This project closes that gap. Upload a document, ask a question in plain English, and get a grounded answer that points back to the specific passages it came from. It's the same pattern that powers most enterprise AI assistants today — and building it end-to-end is the cleanest way to demonstrate that you understand how Retrieval-Augmented Generation actually works under the hood.

This isn't a wrapper around an LLM API. It's a full RAG pipeline with explicit components for parsing, chunking, embedding, storage, retrieval, and generation — each one designed to be inspectable, swappable, and tunable.

---

## What it does

- Accepts document uploads through a Streamlit interface
- Parses and extracts raw text from the document
- Splits the text into overlapping chunks optimized for retrieval accuracy
- Generates dense vector embeddings using Sentence Transformers
- Stores embeddings in a Qdrant vector database with associated metadata
- Embeds incoming user questions the same way and retrieves the top-K most relevant chunks via semantic similarity
- Passes the retrieved chunks plus the question to an LLM to generate a grounded answer
- Displays the answer alongside the source chunks the model relied on, so the user can verify

---

## Architecture

![Architecture]<img width="609" height="695" alt="image" src="https://github.com/user-attachments/assets/9cdf4d19-5493-45d0-9562-697021c76456" />


The system is built as a clean RAG pipeline with each stage handling one concern. The vector store sits at the center of the system — every interaction flows either *into* it (embedding new documents) or *out of* it (retrieving relevant chunks at query time). Keeping these two flows clearly separated makes the system easy to debug and easy to extend.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Embedding Model | Sentence Transformers (all-MiniLM-L6-v2) |
| Vector Database | Qdrant |
| LLM | OpenAI / Groq |
| UI Framework | Streamlit |
| Language | Python |
| Package Manager | uv |

---

## Design Decisions

**Chunking strategy matters more than the LLM.** A surprising amount of RAG quality comes from getting chunk size and overlap right. Too small and chunks lose context; too large and retrieval becomes imprecise. This system uses 512-token chunks with 50-token overlap as the default — tuned empirically for typical document layouts.

**Embedding model choice is a tradeoff between speed and quality.** all-MiniLM-L6-v2 is the workhorse choice — small enough to run locally without a GPU, fast enough to embed long documents in seconds, and strong enough for most semantic retrieval tasks. A larger model would improve quality marginally; this one ships.

**Qdrant over Chroma or FAISS.** Qdrant offers production-grade performance, runs locally for development, and scales to managed cloud for production with no code changes. It's also extremely fast for the cosine-similarity retrieval pattern that RAG depends on.

**Show the sources alongside the answer.** Trust in LLM output is fragile. By displaying the retrieved chunks that grounded each answer, the user can verify the model isn't hallucinating, and can quickly judge whether the retrieval found the right context. This is the single most important UX decision in any RAG system intended for real use.

**Modular component layout.** Each part of the pipeline — data loader, chunker, embedder, vector DB interface — lives in its own file. This makes the system easy to extend (swap Qdrant for Pinecone, swap the embedder for OpenAI embeddings) and easy to debug (you can test each stage in isolation).

---

## What I Learned

- How RAG actually works under the hood — not as a buzzword, but as a clean separation of indexing, retrieval, and generation that you can reason about and tune at each step
- That chunking is the most underrated decision in RAG, and small changes to chunk size and overlap meaningfully change answer quality
- How to think about a vector database as a *system* — not just a tool — including how embeddings are stored, retrieved, and scored
- How to keep an LLM-powered system inspectable: surfacing retrieved chunks alongside answers is a UX choice that doubles as a debugging tool
- How to structure a Python project around a real ML pipeline, with components that can be swapped or extended independently

---

## Roadmap

- Support for multi-document collections (ask questions across a folder of PDFs)
- Retrieval evaluation harness — measure retrieval quality independent of LLM quality
- Hybrid retrieval (combining semantic + keyword search) for documents where exact-match terms matter
- Streaming answer generation in the UI

---

## License

MIT
