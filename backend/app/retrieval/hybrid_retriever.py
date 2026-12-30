from app.retrieval.vector_retriever import vector_retriever
from app.retrieval.bm25_retriever import bm25_retriever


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

        # 1. Retrieve candidates from both engines
        vector_results = vector_retriever.retrieve(
            query=query,
            limit=candidate_limit
        )

        bm25_results = bm25_retriever.retrieve(
            query=query,
            limit=candidate_limit
        )

        # 2. Combine rankings using Reciprocal Rank Fusion
        fused_results = {}

        for method, results in [
            ("vector", vector_results),
            ("bm25", bm25_results)
        ]:

            for rank, result in enumerate(results, start=1):

                chunk_id = result["chunk_id"]

                if chunk_id not in fused_results:
                    fused_results[chunk_id] = {
                        **result,
                        "rrf_score": 0.0,
                        "retrieval_sources": []
                    }

                fused_results[chunk_id]["rrf_score"] += (
                    1.0 / (self.RRF_K + rank)
                )

                if method not in fused_results[chunk_id]["retrieval_sources"]:
                    fused_results[chunk_id]["retrieval_sources"].append(method)

        # 3. Sort by fused score
        ranked_results = sorted(
            fused_results.values(),
            key=lambda item: item["rrf_score"],
            reverse=True
        )

        # 4. Return final results
        return ranked_results[:limit]


hybrid_retriever = HybridRetriever()
