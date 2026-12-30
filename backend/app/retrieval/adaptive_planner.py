from app.llm.gemini_client import gemini_client


class AdaptiveRetrievalPlanner:

    VALID_STRATEGIES = {
        "vector",
        "bm25",
        "graph",
        "hybrid"
    }

    def plan(self, query: str) -> dict:

        if not query.strip():
            raise ValueError("Query cannot be empty")

        prompt = f"""
You are the adaptive retrieval planner for NEXUS GraphRAG.

Choose the best retrieval strategy for this question.

Available strategies:
- vector: semantic similarity and conceptual questions
- bm25: exact keywords, names, phrases and identifiers
- graph: entity relationships and multi-hop reasoning
- hybrid: complex questions requiring multiple retrieval methods

Return ONLY valid JSON:
{{
    "strategy": "hybrid",
    "reason": "Short explanation"
}}

Question:
{query}
"""

        response = gemini_client.generate(prompt)

        import json
        import re

        cleaned = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            response.strip(),
            flags=re.IGNORECASE
        )

        try:
            result = json.loads(cleaned)
        except json.JSONDecodeError as error:
            raise ValueError(
                "Planner returned invalid JSON"
            ) from error

        strategy = result.get("strategy", "").lower()

        if strategy not in self.VALID_STRATEGIES:
            raise ValueError(
                f"Invalid retrieval strategy: {strategy}"
            )

        return {
            "query": query,
            "strategy": strategy,
            "reason": result.get("reason", "")
        }


adaptive_planner = AdaptiveRetrievalPlanner()
