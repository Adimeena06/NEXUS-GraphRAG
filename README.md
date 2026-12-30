# NEXUS GraphRAG|
![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Build](https://github.com/Adimeena06/NEXUS-GraphRAG/actions/workflows/ci.yml/badge.svg)
![Status](https://img.shields.io/badge/Status-Research%20Prototype-orange)

### Agentic Multilingual Graph Retrieval with Explainable Evidence Paths

**NEXUS GraphRAG** is an experimental AI research and engineering project exploring how adaptive retrieval, multilingual semantic search, lexical matching, and knowledge graphs can work together to improve document question answering.

The system combines dense vector retrieval, BM25 lexical retrieval, graph-based retrieval, and cross-encoder reranking. A Gemini-powered planner selects a retrieval strategy based on the incoming query.

> **Project status:** Active research prototype — core components are under development and integration. Not production-ready.

---

## Overview

Traditional Retrieval-Augmented Generation (RAG) systems primarily retrieve semantically similar text chunks. However, semantic similarity alone may not capture relationships between concepts, entities, and information distributed across multiple documents.

NEXUS explores a hybrid approach:

- **Multilingual embeddings:** BGE-M3 for semantic representations.
- **Lexical retrieval:** BM25 for keyword-sensitive matching.
- **Knowledge graph:** Neo4j for storing documents, chunks, entities, and relationships.
- **Adaptive planning:** Gemini selects an appropriate retrieval strategy.
- **Hybrid retrieval:** Reciprocal Rank Fusion combines vector and BM25 results.
- **Reranking:** BGE Reranker improves the ordering of retrieved candidates.

The research direction is to investigate whether adaptive, graph-guided retrieval can improve retrieval quality and evidence traceability across English, Hindi, and Hinglish queries.

## System Architecture

```mermaid
flowchart TD
    A["Document Input<br/>PDF / DOCX / TXT"] --> B["Document Parser"]
    B --> C["Text Chunking"]
    C --> D["BGE-M3 Embeddings"]
    C --> E["Gemini Entity & Relation Extraction"]
    D --> F[("Qdrant Vector Database")]
    E --> G[("Neo4j Knowledge Graph")]
    C --> G

    H["User Query"] --> I["Gemini Adaptive Planner"]
    I --> J{"Retrieval Strategy"}

    J --> K["Vector Retrieval"]
    J --> L["BM25 Retrieval"]
    J --> M["Graph Retrieval"]
    J --> N["Hybrid Retrieval"]

    K --> O["Candidate Results"]
    L --> O
    M --> O
    N --> O

    O --> P["BGE Cross-Encoder Reranker"]
    P --> Q["Ranked Evidence"]
```

*The diagram represents the current component architecture. A complete question-answering API, answer generation pipeline, and end-to-end orchestration are still under development.*

## Current Capabilities

| Component | Technology | Current implementation |
|---|---|---|
| API foundation | FastAPI | Root and health endpoints |
| Document parsing | PyMuPDF, python-docx | PDF, DOCX, TXT |
| Text chunking | Custom Python | Overlapping character-based chunks |
| Embeddings | BAAI/bge-m3 | 1024-dimensional dense vectors |
| Vector database | Qdrant Cloud | Vector storage and similarity search |
| Knowledge graph | Neo4j Aura | Document, Chunk, Entity nodes and relationships |
| Entity extraction | Gemini | Entity and relationship extraction |
| Vector retrieval | Qdrant | Semantic retrieval |
| Lexical retrieval | BM25Plus | Keyword-based retrieval |
| Hybrid retrieval | Reciprocal Rank Fusion | Vector + BM25 fusion |
| Graph retrieval | Neo4j | Graph-backed chunk retrieval and entity expansion |
| Adaptive planning | Gemini | Vector, BM25, graph, or hybrid strategy selection |
| Reranking | BAAI/bge-reranker-v2-m3 | Cross-encoder candidate reranking |

### Multilingual Direction

The system is designed to support:

- English
- Hindi
- Hinglish

BGE-M3 provides multilingual embedding capabilities, while the Gemini extraction and planning prompts are designed to handle these language inputs.

Comprehensive multilingual benchmarking has not yet been completed.

## Technical Workflow

### 1. Document ingestion

1. Parse supported document formats.
2. Generate a stable document identifier using SHA-256.
3. Split document text into overlapping chunks.
4. Generate dense embeddings using BGE-M3.
5. Store document and chunk information in Neo4j.
6. Store chunk vectors and metadata in Qdrant.
7. Extract entities and relationships using Gemini.
8. Store extracted graph information in Neo4j.

### 2. Adaptive retrieval

For an incoming query, the adaptive planner classifies the retrieval requirement into one of four strategies:

| Strategy | Purpose |
|---|---|
| Vector | Semantic similarity search |
| BM25 | Keyword and lexical matching |
| Graph | Graph-backed retrieval and entity expansion |
| Hybrid | Combines vector and lexical retrieval |

### 3. Reranking

Retrieved candidates are passed to the BGE cross-encoder reranker. The model evaluates query-document relevance and returns a reordered result list.

### 4. Evidence and explainability

The research direction includes retaining retrieval decisions, source chunks, graph relationships, and evidence provenance so that answers can be traced to their supporting material.

A complete evidence-trace and citation pipeline is not yet implemented.

---

## Knowledge Graph Design

The current graph model uses the following principal node types:

- `Document`
- `Chunk`
- `Entity`

Additional schema constraints are prepared for:

- `Concept`
- `Topic`

Principal relationships include:

```text
(Document)-[:CONTAINS]->(Chunk)

(Chunk)-[:MENTIONS]->(Entity)

(Entity)-[:RELATED_TO]->(Entity)
```

Extracted relationships retain relationship types and supporting text evidence where available.

These extracted relationships represent information found in source documents; they should not automatically be interpreted as independently verified facts.

## Technology Stack

| Layer | Technologies |
|---|---|
| Language | Python 3.11 |
| Backend | FastAPI, Uvicorn |
| Validation | Pydantic, pydantic-settings |
| Embedding model | BAAI/bge-m3 |
| Reranking model | BAAI/bge-reranker-v2-m3 |
| LLM | Google Gemini API |
| Vector database | Qdrant |
| Graph database | Neo4j |
| Lexical retrieval | rank-bm25 |
| Document processing | PyMuPDF, python-docx |
| ML framework | Sentence Transformers |

## Repository Structure

```text
nexus-graphrag/
│
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   └── config.py
│   │   │
│   │   ├── databases/
│   │   │   ├── neo4j_client.py
│   │   │   ├── neo4j_schema.py
│   │   │   ├── qdrant_client.py
│   │   │   └── graph_operations.py
│   │   │
│   │   ├── embeddings/
│   │   │   └── embedding_service.py
│   │   │
│   │   ├── graph/
│   │   │   ├── entity_extractor.py
│   │   │   ├── extraction_schema.py
│   │   │   └── graph_extraction_service.py
│   │   │
│   │   ├── ingestion/
│   │   │   ├── document_parser.py
│   │   │   ├── text_chunker.py
│   │   │   └── ingestion_service.py
│   │   │
│   │   ├── llm/
│   │   │   └── gemini_client.py
│   │   │
│   │   ├── retrieval/
│   │   │   ├── adaptive_planner.py
│   │   │   ├── adaptive_retriever.py
│   │   │   ├── vector_retriever.py
│   │   │   ├── bm25_retriever.py
│   │   │   ├── graph_retriever.py
│   │   │   ├── hybrid_retriever.py
│   │   │   └── reranker.py
│   │   │
│   │   ├── vectorstore/
│   │   │   └── vector_store.py
│   │   │
│   │   └── main.py
│   │
│   ├── sample_documents/
│   ├── requirements.txt
│   └── .env.example
│
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11
- Neo4j Aura database
- Qdrant Cloud cluster
- Google Gemini API key
- Git

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd nexus-graphrag
```

### 2. Create and activate a virtual environment

```bash
cd backend

python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Git Bash:

```bash
source venv/Scripts/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create your local environment file from the example:

Git Bash:

```bash
cp .env.example .env
```

PowerShell:

```powershell
Copy-Item .env.example .env
```

Add your own credentials to `.env`:

```env
NEO4J_URI=neo4j+s://your-instance-id.databases.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password

QDRANT_URL=https://your-qdrant-cluster
QDRANT_API_KEY=your_qdrant_api_key

GEMINI_API_KEY=your_gemini_api_key
```

**Never commit `.env` or publish API keys and database passwords.**

### 5. Start the API

From the `backend/` directory:

```bash
uvicorn app.main:app --reload
```

Available endpoints:

| Endpoint | Purpose |
|---|---|
| `/` | Basic project information |
| `/health` | API health check |
| `/docs` | Interactive FastAPI documentation |

The current API is a foundation. Document upload and question-answering endpoints are not yet available.

---

## Research Direction

### Research question

Can adaptive multilingual retrieval combining semantic search, lexical matching, and knowledge-graph context improve retrieval quality and evidence traceability compared with conventional RAG approaches?

### Planned experimental baselines

1. Dense vector RAG
2. BM25 lexical retrieval
3. Hybrid BM25 + vector retrieval
4. Standard graph-guided retrieval
5. Adaptive retrieval
6. Adaptive retrieval with reranking
7. Multilingual adaptive graph retrieval

### Proposed evaluation metrics

| Evaluation area | Metrics |
|---|---|
| Retrieval quality | Recall@K, Precision@K, MRR, NDCG |
| Entity extraction | Entity precision, recall, F1 |
| Relationship extraction | Relationship precision, recall, F1 |
| Answer quality | Faithfulness, answer relevancy |
| Evidence quality | Citation precision, citation coverage |
| Efficiency | Latency, throughput, token usage, API cost |
| Multilingual performance | Cross-lingual Recall@K |

**Research integrity:** These are proposed evaluation dimensions, not completed experimental results. Quantitative claims will be added only after reproducible experiments.

## Development Roadmap

- [x] FastAPI application foundation
- [x] Neo4j database connection
- [x] Qdrant database connection
- [x] Graph schema and core graph operations
- [x] PDF, DOCX, and TXT parsing
- [x] Text chunking
- [x] BGE-M3 dense embeddings
- [x] Qdrant vector storage
- [x] Gemini entity and relationship extraction
- [x] Vector retrieval
- [x] BM25 retrieval
- [x] Hybrid retrieval with RRF
- [x] Graph-backed retrieval
- [x] Gemini adaptive retrieval planner
- [x] BGE cross-encoder reranker implementation
- [ ] Full end-to-end ingestion validation
- [ ] End-to-end adaptive retrieval evaluation
- [ ] Answer generation with grounded citations
- [ ] Explainable evidence-path tracing
- [ ] LangGraph workflow orchestration
- [ ] OCR and scanned-document support
- [ ] Retrieval and answer-quality benchmark suite
- [ ] Frontend application
- [ ] Deployment and production hardening

## Current Limitations

NEXUS is an experimental prototype. Known limitations include:

- No complete public upload or question-answering API yet.
- No frontend application.
- No integrated LangGraph workflow yet.
- No OCR support for scanned documents.
- Chunking is character-based rather than sentence- or structure-aware.
- BM25 currently rebuilds its index from graph-stored chunks during retrieval.
- BGE-M3 is currently used for dense embeddings; sparse-vector retrieval is not integrated.
- Graph retrieval and entity expansion are still relatively simple.
- Cross-store writes are not transactional.
- Comprehensive evaluation and benchmark results are pending.

These limitations are part of the ongoing engineering and research work.

## Engineering Principles

- **Reproducibility:** Keep dependencies and experimental configurations explicit.
- **Evidence grounding:** Preserve source text and provenance for extracted information.
- **Modularity:** Separate ingestion, embeddings, graph operations, retrieval, and LLM integration.
- **Security:** Keep credentials outside source control.
- **Honest evaluation:** Report measured results rather than assumed improvements.

## References

- [BGE-M3 — Multilingual Embedding Model](https://huggingface.co/BAAI/bge-m3)
- [BGE Reranker v2 M3](https://huggingface.co/BAAI/bge-reranker-v2-m3)
- [Neo4j Documentation](https://neo4j.com/docs/)
- [Qdrant Documentation](https://qdrant.tech/documentation/)
- [Google Gemini API Documentation](https://ai.google.dev/gemini-api/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Sentence Transformers Documentation](https://sbert.net/)

---

## Author

**Aditya Meena**

MCA — Artificial Intelligence & Machine Learning

IILM University, Greater Noida, India

- GitHub: [@Adimeena06](https://github.com/Adimeena06)
- LinkedIn: [Aditya Meena](https://www.linkedin.com/in/aditya-meena-3ba22b326/)

---

*Built as an ongoing AI engineering and research project.*
