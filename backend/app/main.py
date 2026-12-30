
from fastapi import FastAPI

app = FastAPI(
    title="NEXUS GraphRAG API",
    description=(
        "Agentic Multilingual GraphRAG "
        "with Explainable Retrieval Paths"
    ),
    version="0.1.0"
)


@app.get("/")
async def root():
    return {
        "project": "NEXUS GraphRAG",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }
