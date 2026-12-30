# NEXUS GraphRAG — System Architecture

## 1. Overview

NEXUS GraphRAG is an experimental multilingual GraphRAG research project combining dense retrieval, lexical search, knowledge graphs, adaptive retrieval planning, and reranking.

Its goal is to explore better retrieval quality, evidence grounding, and explainability.

## 2. System Architecture

```mermaid
flowchart TD
    A[Source Documents] --> B[Document Parser]
    B --> C[Text Chunker]
    C --> D[BGE-M3 Embeddings]
    C --> E[Gemini Entity Extraction]

    D --> F[(Qdrant Vector Database)]
    E --> G[(Neo4j Knowledge Graph)]

    F --> H[Vector Retrieval]
    G --> I[Graph Retrieval]
    G --> J[BM25 Retrieval]

    H --> K[Hybrid Retrieval / RRF]
    J --> K
    I --> K

    L[Gemini Adaptive Planner] --> H
    L --> I
    L --> J

    K --> M[BGE Cross-Encoder Reranker]
    M --> N[Retrieved Evidence]
    N --> O[Future Answer Generation]
```

Note: This represents implemented components and the intended architecture. The complete end-to-end query and answer-generation workflow remains under development.

## 3. Document Ingestion

### Document Parsing

Supported formats:
- PDF using PyMuPDF
- DOCX using python-docx
- TXT

Scanned PDF OCR is not implemented.

### Text Chunking

Current configuration:
- Chunk size: 800 characters
- Overlap: 150 characters

### Embeddings

Model: BAAI/bge-m3

Embedding dimension: 1024

Dense embeddings are stored in Qdrant.

### Entity Extraction

Google Gemini extracts entities and relationships from document chunks. Extracted information and source evidence are stored in Neo4j.

## 4. Database Architecture

### Qdrant

- Dense vector storage
- Chunk metadata storage
- Similarity-based retrieval

Collection: `nexus_documents`

Distance metric: Cosine similarity.

### Neo4j

- Document and chunk nodes
- Entity and concept nodes
- Relationships between extracted entities
- Graph-based retrieval

## 5. Retrieval Components

| Component | Responsibility |
|---|---|
| Vector Retrieval | Dense semantic search using BGE-M3 |
| BM25 | Lexical keyword retrieval |
| Graph Retrieval | Knowledge graph-based retrieval |
| Hybrid Retrieval | Combines vector and lexical results using RRF |
| Adaptive Planner | Selects a retrieval strategy using Gemini |
| Reranker | Reorders candidates using BGE cross-encoder |

## 6. Backend

Framework: FastAPI

Currently available endpoints:
- `GET /`
- `GET /health`

API documentation: `/docs`

A complete upload and question-answering API is still pending.

## 7. Technology Stack

- Python
- FastAPI
- BGE-M3
- BGE Reranker v2 M3
- Qdrant
- Neo4j
- Google Gemini
- BM25
- Reciprocal Rank Fusion
- PyMuPDF
- python-docx

## 8. Current Limitations

1. Complete ingestion-to-answer workflow is not yet validated.
2. Full question-answering API is pending.
3. Answer generation and grounded citations are pending.
4. OCR is not implemented.
5. Chunking currently uses character-based splitting.
6. BM25 index is rebuilt during retrieval.
7. Dense retrieval is implemented; sparse BGE-M3 retrieval is not.
8. Cross-database ingestion is not transactional.
9. Systematic benchmarks have not been conducted.
10. LangGraph is not yet integrated.

## 9. Planned Work

- Complete end-to-end query execution.
- Improve multilingual retrieval.
- Implement explainable evidence paths.
- Add grounded answer generation.
- Build automated tests.
- Benchmark against conventional RAG and GraphRAG approaches.

## 10. Research Question

Can adaptive multilingual graph-guided retrieval improve retrieval quality and evidence traceability compared with conventional vector-based and hybrid RAG approaches?

Potential evaluation metrics:
- Recall@K
- Precision@K
- Mean Reciprocal Rank
- NDCG
- Citation precision
- Evidence-path completeness
- Retrieval latency

No performance improvements are claimed until experiments have been conducted.
