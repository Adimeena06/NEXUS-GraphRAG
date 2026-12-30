import json

from app.llm.gemini_client import gemini_client


class AnswerGenerator:

    def _collect_graph_claims(self, results):
        claims = {}
        unverified_claims = []

        for result in results:
            source_text = result.get("text", "")
            document_id = result.get("document_id")
            chunk_id = result.get("chunk_id")

            for relationship in result.get("relationships", []):
                claim = {
                    "claim_id": relationship.get("claim_id"),
                    "relation_type": relationship.get("relation_type"),
                    "source_entity": relationship.get("source_entity"),
                    "target_entity": relationship.get("target_entity"),
                    "evidence": relationship.get("evidence"),
                    "document_id": relationship.get("document_id"),
                    "chunk_id": relationship.get("chunk_id"),
                    "evidence_start_char": relationship.get("evidence_start_char"),
                    "evidence_end_char": relationship.get("evidence_end_char"),
                    "language": relationship.get("language"),
                    "extraction_confidence": relationship.get(
                        "extraction_confidence"
                    ),
                }

                start = claim["evidence_start_char"]
                end = claim["evidence_end_char"]
                evidence = claim["evidence"]

                verified = (
                    bool(claim["claim_id"])
                    and claim["document_id"] == document_id
                    and claim["chunk_id"] == chunk_id
                    and isinstance(start, int)
                    and isinstance(end, int)
                    and isinstance(evidence, str)
                    and 0 <= start < end <= len(source_text)
                    and source_text[start:end] == evidence
                )

                claim["provenance_verified"] = verified

                if verified:
                    semantic_key = (
                        claim["document_id"],
                        claim["chunk_id"],
                        (claim["source_entity"] or "").casefold().strip(),
                        (claim["relation_type"] or "").casefold().strip(),
                        (claim["target_entity"] or "").casefold().strip(),
                        (claim["evidence"] or "").strip()
                    )

                    claims.setdefault(semantic_key, claim)
                else:
                    unverified_claims.append(claim)

        return list(claims.values()), unverified_claims

    def generate(self, query: str, retrieval_report: dict) -> dict:

        if not query.strip():
            raise ValueError("Query cannot be empty")

        results = retrieval_report.get("results", [])

        if not results:
            return {
                "query": query,
                "answer": "I could not find sufficient evidence to answer this question.",
                "citations": [],
                "graph_claims": [],
                "unverified_graph_claims": [],
                "strategy": retrieval_report.get("strategy")
            }

        sources = []
        evidence_blocks = []

        for index, result in enumerate(results, start=1):

            source = {
                "citation_id": index,
                "filename": result.get("filename"),
                "document_id": result.get("document_id"),
                "chunk_id": result.get("chunk_id"),
                "rerank_score": result.get("rerank_score")
            }

            sources.append(source)

            evidence_blocks.append(
                f"""
[SOURCE {index}]
Filename: {source['filename']}
Document ID: {source['document_id']}
Chunk ID: {source['chunk_id']}
Evidence:
{result.get('text', '')}
"""
            )

        graph_claims, unverified_claims = self._collect_graph_claims(results)

        verified_claims_json = json.dumps(
            graph_claims,
            ensure_ascii=False,
            indent=2
        )

        unverified_claims_json = json.dumps(
            unverified_claims,
            ensure_ascii=False,
            indent=2
        )

        evidence = "\n".join(evidence_blocks)

        prompt = f"""
You are the grounded answer generation engine of NEXUS GraphRAG.

Answer the user's question using ONLY the supplied source evidence
and provenance-verified graph claims.

STRICT RULES:
1. Do not invent facts or use outside knowledge.
2. Cite factual claims using numbered citations such as [1] or [2].
3. Every factual paragraph must have appropriate citations.
4. If evidence is insufficient, clearly say so.
5. Do not invent source filenames, chunk IDs, or citations.
6. Explain uncertainty instead of guessing.
7. Distinguish contradictory claims. Never silently merge or discard them.
8. Extraction confidence measures extraction certainty, NOT whether a claim is true.
9. Unverified graph claims must NOT be treated as established evidence.
10. A graph claim must be supported by its associated source text.
11. Write a clear, well-structured answer.

USER QUESTION:
{query}

RETRIEVED SOURCE EVIDENCE:
{evidence}

PROVENANCE-VERIFIED GRAPH CLAIMS:
{verified_claims_json}

UNVERIFIED GRAPH CLAIMS (DO NOT USE AS FACTUAL EVIDENCE):
{unverified_claims_json}

Generate the answer now.
"""

        answer = gemini_client.generate(prompt).strip()

        return {
            "query": query,
            "answer": answer,
            "strategy": retrieval_report.get("strategy"),
            "reason": retrieval_report.get("reason"),
            "citations": sources,
            "graph_claims": graph_claims,
            "unverified_graph_claims": unverified_claims
        }


answer_generator = AnswerGenerator()
