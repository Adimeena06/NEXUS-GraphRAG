import re
from rank_bm25 import BM25Plus

from app.databases.neo4j_client import neo4j_client


class BM25Retriever:

    def tokenize(self, text: str) -> list:
        return re.findall(r"\b\w+\b", text.lower())

    def retrieve(self, query: str, limit: int = 5) -> list:

        if not query.strip():
            raise ValueError("Query cannot be empty")

        if limit <= 0:
            raise ValueError("Limit must be positive")

        # Fetch document chunks
        with neo4j_client.driver.session() as session:
            records = session.run(
                """
                MATCH (d:Document)-[:CONTAINS]->(c:Chunk)
                RETURN c.id AS chunk_id,
                       d.id AS document_id,
                       d.filename AS filename,
                       c.text AS text
                """
            )

            documents = [dict(record) for record in records]

        if not documents:
            return []

        # Tokenize documents and query
        tokenized_documents = [
            self.tokenize(document["text"])
            for document in documents
        ]

        query_tokens = self.tokenize(query)

        if not query_tokens:
            return []

        # Build BM25Plus index
        bm25 = BM25Plus(tokenized_documents)

        scores = bm25.get_scores(query_tokens)

        # Keep only documents with actual keyword overlap
        query_terms = set(query_tokens)

        ranked_indices = [
            index
            for index, tokens in enumerate(tokenized_documents)
            if query_terms.intersection(tokens)
        ]

        ranked_indices.sort(
            key=lambda index: scores[index],
            reverse=True
        )

        results = []

        for index in ranked_indices[:limit]:
            result = documents[index].copy()
            result["score"] = float(scores[index])
            result["retrieval_method"] = "bm25"

            results.append(result)

        return results


bm25_retriever = BM25Retriever()
