import re
from typing import TypedDict, Any

from langgraph.graph import StateGraph, END

from app.retrieval.adaptive_planner import adaptive_planner
from app.retrieval.vector_retriever import vector_retriever
from app.retrieval.bm25_retriever import bm25_retriever
from app.retrieval.graph_retriever import graph_retriever
from app.retrieval.hybrid_retriever import hybrid_retriever
from app.retrieval.reranker import reranker
from app.llm.answer_generator import answer_generator


class NexusState(TypedDict, total=False):
    query: str
    limit: int
    candidate_limit: int
    strategy: str
    reason: str
    retry_count: int
    retrieval_report: dict
    evidence_sufficient: bool
    best_rerank_score: float | None
    response: dict
    citation_validation: dict


RETRIEVERS = {
    "vector": vector_retriever,
    "bm25": bm25_retriever,
    "graph": graph_retriever,
    "hybrid": hybrid_retriever
}


def plan_retrieval(state):
    plan = adaptive_planner.plan(state["query"])

    return {
        "strategy": plan["strategy"],
        "reason": plan["reason"],
        "retry_count": 0
    }


def retrieve_documents(state):
    candidates = RETRIEVERS[state["strategy"]].retrieve(
        query=state["query"],
        limit=state["candidate_limit"]
    )

    ranked = reranker.rerank(
        query=state["query"],
        documents=candidates,
        top_k=state["limit"]
    )

    report = {
        "query": state["query"],
        "strategy": state["strategy"],
        "reason": state["reason"],
        "candidate_count": len(candidates),
        "total_results": len(ranked),
        "results": ranked
    }

    return {"retrieval_report": report}


def check_retrieval_quality(state):
    report = state["retrieval_report"]

    usable_results = [
        result for result in report["results"]
        if isinstance(result.get("text"), str)
        and result["text"].strip()
    ]

    scores = [
        float(result["rerank_score"])
        for result in usable_results
        if result.get("rerank_score") is not None
    ]

    best_score = max(scores) if scores else None

    return {
        "evidence_sufficient": best_score is not None and best_score >= 0.0,
        "best_rerank_score": best_score
    }


def prepare_hybrid_retry(state):
    return {
        "strategy": "hybrid",
        "reason": (
            "Initial retrieval returned no usable evidence; "
            "retrying with hybrid retrieval."
        ),
        "retry_count": state["retry_count"] + 1
    }


def route_after_quality_check(state):
    if state["evidence_sufficient"]:
        return "generate"

    if state["retry_count"] < 1 and state["strategy"] != "hybrid":
        return "retry"

    return "insufficient"


def return_insufficient_answer(state):
    return {
        "response": {
            "query": state["query"],
            "answer": "I could not find sufficiently relevant evidence to answer this question reliably. Please provide a relevant document or rephrase your query.",
            "strategy": state["strategy"],
            "reason": "Evidence remained below the relevance threshold after retrieval.",
            "citations": [],
            "graph_claims": [],
            "unverified_graph_claims": []
        }
    }


def generate_answer(state):
    response = answer_generator.generate(
        query=state["query"],
        retrieval_report=state["retrieval_report"]
    )

    return {"response": response}


def validate_answer(state):
    response = state["response"]
    citations = response.get("citations", [])

    valid_ids = {
        str(source["citation_id"])
        for source in citations
    }

    used_ids = set(
        re.findall(r"\[(\d+)\]", response.get("answer", ""))
    )

    unknown_ids = sorted(used_ids - valid_ids, key=int)

    return {
        "citation_validation": {
            "valid": len(unknown_ids) == 0,
            "unknown_citations": unknown_ids,
            "source_count": len(citations)
        }
    }


def build_workflow():
    workflow = StateGraph(NexusState)

    workflow.add_node("plan_retrieval", plan_retrieval)
    workflow.add_node("retrieve_documents", retrieve_documents)
    workflow.add_node("check_quality", check_retrieval_quality)
    workflow.add_node("prepare_hybrid_retry", prepare_hybrid_retry)
    workflow.add_node("generate_answer", generate_answer)
    workflow.add_node("insufficient_answer", return_insufficient_answer)
    workflow.add_node("validate_answer", validate_answer)

    workflow.set_entry_point("plan_retrieval")

    workflow.add_edge("plan_retrieval", "retrieve_documents")
    workflow.add_edge("retrieve_documents", "check_quality")

    workflow.add_conditional_edges(
        "check_quality",
        route_after_quality_check,
        {
            "retry": "prepare_hybrid_retry",
            "generate": "generate_answer",
            "insufficient": "insufficient_answer"
        }
    )

    workflow.add_edge("prepare_hybrid_retry", "retrieve_documents")
    workflow.add_edge("insufficient_answer", "validate_answer")
    workflow.add_edge("generate_answer", "validate_answer")
    workflow.add_edge("validate_answer", END)

    return workflow.compile()


nexus_workflow = build_workflow()
