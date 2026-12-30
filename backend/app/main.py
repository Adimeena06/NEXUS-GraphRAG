import tempfile
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel, Field

from app.ingestion.ingestion_service import ingestion_service
from app.agents.graph_workflow import nexus_workflow


app = FastAPI(
    title="NEXUS GraphRAG API",
    description=(
        "Agentic Multilingual GraphRAG "
        "with Explainable Retrieval Paths"
    ),
    version="0.2.0"
)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE = 20 * 1024 * 1024


class QueryRequest(BaseModel):
    query: str = Field(min_length=1, max_length=4000)
    limit: int = Field(default=5, ge=1, le=20)
    candidate_limit: int = Field(default=15, ge=1, le=50)


@app.get("/")
async def root():
    return {
        "project": "NEXUS GraphRAG",
        "status": "running",
        "version": "0.2.0"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):

    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    if not filename or extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are supported."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 20 MB upload limit."
        )

    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            suffix=extension,
            delete=False
        ) as temporary_file:
            temporary_file.write(content)
            temporary_path = Path(temporary_file.name)

        result = ingestion_service.ingest_document(
            str(temporary_path),
            original_filename=filename
        )

        result["filename"] = filename
        return result

    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document ingestion failed: {type(error).__name__}"
        ) from error

    finally:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()


@app.post("/api/query")
async def query_documents(request: QueryRequest):

    query = request.query.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty."
        )

    try:
        workflow_result = nexus_workflow.invoke({
            "query": query,
            "limit": request.limit,
            "candidate_limit": request.candidate_limit
        })

        retrieval_report = workflow_result["retrieval_report"]
        response = workflow_result["response"]

        return {
            "status": "success",
            **response,
            "candidate_count": retrieval_report["candidate_count"],
            "total_results": retrieval_report["total_results"],
            "agentic_workflow": {
                "enabled": True,
                "retry_count": workflow_result["retry_count"],
                "citation_validation": workflow_result["citation_validation"]
            }
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Query processing failed: {type(error).__name__}"
        ) from error

@app.get("/api/documents")
async def list_documents():
    from app.databases.neo4j_client import neo4j_client

    query = """
    MATCH (d:Document)
    CALL {
        WITH d
        OPTIONAL MATCH (d)-[:CONTAINS]->(c:Chunk)
        RETURN count(DISTINCT c) AS total_chunks
    }
    CALL {
        WITH d
        OPTIONAL MATCH (d)-[:CONTAINS]->(:Chunk)-[:MENTIONS]->(e:Entity)
        RETURN count(DISTINCT e) AS total_entities
    }
    CALL {
        WITH d
        OPTIONAL MATCH ()-[r]-()
        WHERE r.document_id = d.id
        RETURN count(DISTINCT r) AS total_relationships
    }
    RETURN d.id AS document_id,
           d.filename AS filename,
           total_chunks,
           total_entities,
           total_relationships
    ORDER BY filename
    """

    with neo4j_client.driver.session() as session:
        documents = [dict(record) for record in session.run(query)]

    return {"documents": documents}

