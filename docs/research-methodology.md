# NEXUS GraphRAG — Research Methodology

## 1. Research Overview

NEXUS GraphRAG investigates adaptive multilingual retrieval by combining dense vector search, lexical retrieval, knowledge graphs, and LLM-assisted retrieval planning.

The research focuses on improving retrieval relevance, evidence traceability, and cross-lingual information access.

This document describes the proposed research methodology. It does not report completed experimental results.

## 2. Research Question

Can adaptive multilingual graph-guided retrieval improve retrieval quality and evidence traceability compared with conventional vector-based RAG and standard hybrid retrieval approaches?

## 3. Research Objectives

1. Develop a multilingual document retrieval architecture.
2. Combine dense semantic and lexical retrieval.
3. Represent extracted entities and relationships in a knowledge graph.
4. Investigate adaptive retrieval strategy selection.
5. Apply cross-encoder reranking to retrieved candidates.
6. Explore explainable evidence paths.
7. Evaluate retrieval quality using reproducible experiments.

## 4. Research Hypotheses

### H1 — Hybrid Retrieval

Combining dense vector retrieval and BM25 may improve retrieval relevance compared with using either retrieval method independently.

### H2 — Graph-Guided Retrieval

Knowledge graph relationships may provide useful contextual evidence that is not captured by isolated chunk similarity.

### H3 — Adaptive Retrieval

Selecting retrieval strategies according to query characteristics may improve retrieval effectiveness across different query types.

### H4 — Reranking

Cross-encoder reranking may improve the ordering of relevant retrieved candidates.

These are hypotheses to be tested, not established findings.

## 5. Proposed System Design

The architecture consists of five main stages:

1. Document ingestion and preprocessing.
2. Embedding generation and graph construction.
3. Multiple retrieval strategies.
4. Adaptive retrieval planning and reranking.
5. Evidence presentation and eventual answer generation.

### Document Processing

Supported source formats include PDF, DOCX, and TXT.

Documents are parsed, divided into overlapping chunks, and represented through dense embeddings.

### Knowledge Graph Construction

Gemini extracts entities and relationships from text chunks.

Neo4j stores graph entities, relationships, and associated evidence.

### Retrieval

The system includes:
- Dense vector retrieval through Qdrant.
- Lexical retrieval through BM25.
- Graph retrieval through Neo4j.
- Hybrid retrieval through Reciprocal Rank Fusion.
- Adaptive retrieval planning using Gemini.
- Candidate reranking using BGE Reranker.

## 6. Experimental Design

A controlled comparison should be conducted using the same document corpus, query set, relevance judgments, and evaluation conditions.

### Proposed Baselines

| Experiment | Retrieval Strategy |
|---|---|
| B1 | Dense Vector Retrieval |
| B2 | BM25 Retrieval |
| B3 | Hybrid Vector + BM25 |
| B4 | Graph-Based Retrieval |
| B5 | Hybrid Retrieval + Reranking |
| B6 | Adaptive Retrieval |
| B7 | Adaptive GraphRAG |

The final experiment configurations should reflect the capabilities actually implemented and validated.

## 7. Dataset Strategy

The initial evaluation corpus should contain documents in:
- English
- Hindi
- Hinglish

The dataset should include:
- Research and educational documents.
- Technical explanations.
- Entity-rich passages.
- Questions requiring contextual relationships.
- Cross-lingual questions where appropriate.

Each evaluation query should have manually reviewed relevant-document or relevant-chunk judgments.

The final corpus size and query count will be determined before experimentation and documented for reproducibility.

## 8. Evaluation Metrics

### Retrieval Quality

- Precision@K
- Recall@K
- Mean Reciprocal Rank (MRR)
- Normalized Discounted Cumulative Gain (NDCG)

### Graph Extraction Quality

- Entity Precision, Recall, and F1
- Relationship Precision, Recall, and F1

### Evidence Quality

- Citation Precision
- Citation Coverage
- Evidence-Path Completeness

### System Performance

- Retrieval Latency
- End-to-End Latency
- Throughput
- LLM Token Consumption
- Estimated API Cost

### Cross-Lingual Evaluation

Compare retrieval performance across English, Hindi, and Hinglish queries and documents.

## 9. Experimental Procedure

1. Prepare and document the evaluation corpus.
2. Generate document chunks and embeddings.
3. Construct the knowledge graph.
4. Create a fixed query evaluation set.
5. Obtain relevance judgments.
6. Execute each retrieval baseline using identical evaluation conditions.
7. Record retrieved results and rankings.
8. Calculate the selected metrics.
9. Conduct ablation experiments.
10. Analyze limitations and reproducibility.

## 10. Ablation Studies

Potential ablation experiments include:

- Dense retrieval without BM25.
- BM25 without dense retrieval.
- Hybrid retrieval without graph information.
- Hybrid retrieval without reranking.
- Fixed retrieval strategy versus adaptive planning.
- Graph retrieval with and without entity expansion.

These experiments can help identify the contribution of individual components.

## 11. Reproducibility

The final experimental report should record:

- Model names and versions.
- Dataset version and preprocessing decisions.
- Chunk size and overlap.
- Retrieval parameters.
- Reranking parameters.
- LLM model and prompt configuration.
- Evaluation query set.
- Random seeds where applicable.
- Hardware and software environment.

## 12. Threats to Validity

Potential limitations include:

1. Dataset size and domain bias.
2. Inconsistent entity extraction.
3. LLM-generated retrieval-plan variability.
4. Language-specific embedding performance.
5. Subjectivity in relevance judgments.
6. External API latency and availability.
7. Hardware-dependent reranking latency.
8. Differences in computational cost between baselines.

## 13. Current Research Status

NEXUS GraphRAG is an active research and engineering prototype.

Core infrastructure and individual retrieval components have been implemented. Gemini-to-Neo4j extraction and several retrieval integrations have been tested.

Complete end-to-end evaluation, systematic benchmarking, and quantitative performance claims remain future work.

## 14. Expected Contribution

The intended contribution is an experimental architecture and evaluation framework for investigating adaptive multilingual retrieval with graph-based context and evidence traceability.

The value of this approach will be determined through controlled experiments rather than assumed improvements.
