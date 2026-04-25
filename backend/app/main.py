from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import chat, documents, retrieval, settings as settings_router, health
from app.middleware.logging_middleware import RequestLoggingMiddleware


app = FastAPI(title='RAG Enhanced', version='1.0.0')
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)
app.add_middleware(RequestLoggingMiddleware)

app.include_router(health.router, prefix='/health', tags=['health'])
app.include_router(chat.router, prefix='/api/chat', tags=['chat'])
app.include_router(documents.router, prefix='/api/documents', tags=['documents'])
app.include_router(retrieval.router, prefix='/api/retrieval', tags=['retrieval'])
app.include_router(settings_router.router, prefix='/api/settings', tags=['settings'])
