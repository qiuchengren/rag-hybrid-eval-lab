from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str
    conversation_id: str | None = None
    knowledge_space_ids: list[str] = Field(default_factory=list)
    enable_rag: bool = True


class ChatChunk(BaseModel):
    type: str
    content: str
    metadata: dict = Field(default_factory=dict)


class RetrievalRequest(BaseModel):
    query: str
    knowledge_space_ids: list[str] = Field(default_factory=list)
    top_k: int = 5


class RetrievedDocument(BaseModel):
    id: str
    text: str
    score: float
    source: str


class RetrievalResponse(BaseModel):
    documents: list[RetrievedDocument]
    decision: dict


class DocumentUploadResponse(BaseModel):
    document_id: str
    status: str


class RuntimeSettings(BaseModel):
    llm_provider: str
    llm_model: str
    embedding_provider: str
    embedding_model: str
    provider_max_retries: int = 2
    request_timeout_seconds: float = 20.0
    storage_backend: str = 'memory'
    qdrant_collection: str = 'rag_documents'
