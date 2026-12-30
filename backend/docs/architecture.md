# NEXUS GraphRAG — System Architecture

## 1. Overview

NEXUS GraphRAG is an experimental multilingual GraphRAG research
project exploring the combination of dense retrieval, lexical
retrieval, knowledge graphs, adaptive retrieval planning, and
cross-encoder reranking.

The objective is to investigate whether combining these techniques
can improve retrieval quality, evidence grounding, and explainability.

The system uses Python and FastAPI as its backend foundation.

## 2. High-Level Architecture

```mermaid
flowchart TD
    A[Source Documents] --> B[Document Parser]
    B --> C[Text Chunker]
    C --> D[Embedding Service]
    C --> E[Gemini Entity Extraction]

    D --> F[(Qdrant Vector Database)]
    E --> G[(Neo4j Knowledge Graph)]

    G --> H[Adaptive Retrieval Planner]
    F --> I[Vector Retrieval]
    G --> J[Graph Retrieval]
    G --> K[BM25 Retrieval]

    H --> I
    H --> J
    H --> K

    I --> L[Hybrid Retrieval / RRF]
    J --> L
    K --> L

    L --> M[BGE Cross-Encoder Reranker]
    M --> N[Retrieved Evidence]
    N --> O[Future Answer Generation]
```

Note: This diagram represents the implemented components and
intended architecture. A complete end-to-end query and answer
generation workflow is still under development.

## 3. Document Ingestion Pipeline

### 3.1 Document Parsing

The parser supports:
- PDF documents using PyMuPDF.
- DOCX documents using python-docx.
- Plain-text documents.

Scanned PDF OCR is not currently supported.

### 3.2 Text Chunking

Extracted text is divided into smaller chunks.

Current configuration:
- Chunk size: 800 characters.
- Overlap: 150 characters.

Chunk identifiers are generated deterministically to support
consistent document and chunk references.

### 3.3 Embedding Generation

The embedding service uses BAAI/bge-m3.

Generated dense embeddings have 1024 dimensions and are stored
in Qdrant.

### 3.4 Entity and Relationship Extraction

Google Gemini is used to extract entities and relationships
from document chunks.

Extracted information is validated and stored in Neo4j with
source evidence references.

## 4. Storage Architecture

### Qdrant

Responsibilities:
- Store dense document chunk embeddings.
- Maintain chunk metadata.
- Perform vector similarity retrieval.

Collection: `nexus_documents`

Distance metric: Cosine similarity.

### Neo4j

Responsibilities:
- Store documents and chunks.
- Store entities and concepts.
- Represent relationships between entities.
- Support graph-based retrieval.

The graph schema includes document, chunk, entity, concept,
and topic nodes, with constraints and indexes.

## 5. Retrieval Architecture

### Vector Retrieval

Uses BGE-M3 embeddings and Qdrant similarity search.

### Lexical Retrieval

Uses BM25 through rank-bm25 to retrieve relevant text chunks.

### Graph Retrieval

Uses Neo4j to retrieve graph-connected information and related
document chunks.

### Hybrid Retrieval

Combines vector and lexical retrieval using Reciprocal Rank
Fusion (RRF).

### Adaptive Retrieval Planning

Gemini-powered planning selects an appropriate retrieval strategy
from the available retrieval methods.

### Reranking

The BAAI/bge-reranker-v2-m3 cross-encoder is used to rerank
retrieved candidates.

## 6. Backend Architecture

FastAPI provides the backend application foundation.

Current endpoints:
- `GET /` — basic application information.
- `GET /health` — health check.

Interactive API documentation is available through `/docs`
when the application is running.

A complete document-upload and question-answering API is
not yet implemented.

## 7. Technology Stack

| Layer | Technology |
|---|---|
| Language | Python |
| Backend | FastAPI |
| Embeddings | BGE-M3 |
| Reranking | BGE Reranker v2 M3 |
| Vector Database | Qdrant |
| Graph Database | Neo4j |
| LLM | Google Gemini |
| Lexical Search | BM25 |
| Fusion | Reciprocal Rank Fusion |
| Document Parsing | PyMuPDF, python-docx |

## 8. Current Engineering Limitations

The following limitations are acknowledged:

1. The complete ingestion-to-answer workflow is not yet validated.
2. There is no complete public query API.
3. Answer generation and citation presentation are pending.
4. OCR for scanned documents is not implemented.
5. Chunking currently uses character-based splitting.
6. BM25 indexing is rebuilt during retrieval.
7. Dense retrieval currently uses dense embeddings rather than
   a complete dense-plus-sparse BGE-M3 implementation.
8. Cross-database ingestion is not transactional.
9. Systematic retrieval benchmarks have not yet been completed.
10. LangGraph is not yet integrated into the execution pipeline.

## 9. Planned Engineering Work

- Complete end-to-end ingestion and query execution.
- Improve multilingual retrieval evaluation.
- Implement explainable evidence paths.
- Add answer generation with grounded citations.
- Introduce automated unit and integration tests.
- Benchmark against conventional RAG and GraphRAG baselines.
- Evaluate retrieval quality, latency, and faithfulness.

## 10. Research Direction

The central research question is:

Can adaptive multilingual graph-guided retrieval improve retrieval
quality and evidence traceability compared with conventional
vector-based and hybrid RAG approaches?

Potential evaluation metrics include:
- Recall@K
- Precision@K
- Mean Reciprocal Rank
- Normalized Discounted Cumulative Gain
- Citation precision and coverage
- Evidence-path completeness
- Retrieval latency

No performance improvements are claimed until experiments
have been conducted and measured.
