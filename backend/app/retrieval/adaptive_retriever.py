from app.retrieval.adaptive_planner import adaptive_planner
from app.retrieval.vector_retriever import vector_retriever
from app.retrieval.bm25_retriever import bm25_retriever
from app.retrieval.graph_retriever import graph_retriever
from app.retrieval.hybrid_retriever import hybrid_retriever
from app.retrieval.reranker import reranker


class AdaptiveRetriever:

    def retrieve(
        self,
        query: str,
        limit: int = 5,
        candidate_limit: int = 15
    ) -> dict:

        if not query.strip():
            raise ValueError("Query cannot be empty")

        if limit <= 0 or candidate_limit <= 0:
            raise ValueError("Limits must be positive")

        # 1. Plan retrieval strategy
        plan = adaptive_planner.plan(query)
        strategy = plan["strategy"]

        print(f"Selected strategy: {strategy}")
        print(f"Reason: {plan['reason']}")

        # 2. Retrieve candidate chunks
        retrievers = {
            "vector": vector_retriever,
            "bm25": bm25_retriever,
            "graph": graph_retriever,
            "hybrid": hybrid_retriever
        }

        candidates = retrievers[strategy].retrieve(
            query=query,
            limit=candidate_limit
        )

        # 3. Rerank candidates
        ranked_results = reranker.rerank(
            query=query,
            documents=candidates,
            top_k=limit
        )

        # 4. Return final retrieval report
        return {
            "query": query,
            "strategy": strategy,
            "reason": plan["reason"],
            "candidate_count": len(candidates),
            "total_results": len(ranked_results),
            "results": ranked_results
        }


adaptive_retriever = AdaptiveRetriever()
