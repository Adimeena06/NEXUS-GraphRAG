from app.retrieval.vector_retriever import vector_retriever
from app.retrieval.bm25_retriever import bm25_retriever
from app.retrieval.graph_retriever import graph_retriever


class HybridRetriever:

    RRF_K = 60

    def retrieve(
        self,
        query: str,
        limit: int = 5,
        candidate_limit: int = 10
    ) -> list:

        if not query.strip():
            raise ValueError("Query cannot be empty")

        if limit <= 0 or candidate_limit <= 0:
            raise ValueError("Limits must be positive")

        retrieval_sources = [
            ("vector", vector_retriever.retrieve(
                query=query,
                limit=candidate_limit
            )),
            ("bm25", bm25_retriever.retrieve(
                query=query,
                limit=candidate_limit
            )),
            ("graph", graph_retriever.retrieve(
                query=query,
                limit=candidate_limit
            ))
        ]

        fused_results = {}

        for method, results in retrieval_sources:
            for rank, result in enumerate(results, start=1):

                chunk_id = result["chunk_id"]

                if chunk_id not in fused_results:
                    fused_results[chunk_id] = {
                        **result,
                        "rrf_score": 0.0,
                        "retrieval_sources": [],
                        "entities": [],
                        "relationships": []
                    }

                fused = fused_results[chunk_id]

                fused["rrf_score"] += (
                    1.0 / (self.RRF_K + rank)
                )

                if method not in fused["retrieval_sources"]:
                    fused["retrieval_sources"].append(method)

                for key in ("document_id", "filename", "text"):
                    if not fused.get(key) and result.get(key):
                        fused[key] = result[key]

                for entity in result.get("entities") or []:
                    if entity not in fused["entities"]:
                        fused["entities"].append(entity)

                for relationship in result.get("relationships") or []:
                    if relationship not in fused["relationships"]:
                        fused["relationships"].append(relationship)

        ranked_results = sorted(
            fused_results.values(),
            key=lambda item: item["rrf_score"],
            reverse=True
        )

        for result in ranked_results:
            result["retrieval_method"] = "hybrid"

        return ranked_results[:limit]


hybrid_retriever = HybridRetriever()
