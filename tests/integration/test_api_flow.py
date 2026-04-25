import pytest
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    resp = client.get('/health/')
    assert resp.status_code == 200
    assert resp.json()['status'] == 'ok'
    metrics_resp = client.get('/health/metrics')
    assert metrics_resp.status_code == 200
    assert 'total_requests' in metrics_resp.json()


def test_runtime_settings_roundtrip() -> None:
    payload = {
        'llm_provider': 'openai',
        'llm_model': 'gpt-4o-mini',
        'embedding_provider': 'openai',
        'embedding_model': 'text-embedding-3-small',
    }
    resp = client.post('/api/settings/runtime', json=payload)
    assert resp.status_code == 200
    assert resp.json()['llm_provider'] == 'openai'


def test_documents_and_retrieval_flow() -> None:
    upload_resp = client.post(
        '/api/documents/upload',
        files={'file': ('demo.txt', b'RAG is retrieval augmented generation for factual QA.')},
    )
    assert upload_resp.status_code == 200

    r = client.post('/api/retrieval/', json={'query': 'What is RAG?', 'top_k': 3})
    assert r.status_code == 200
    assert len(r.json()['documents']) >= 1


def test_chat_stream() -> None:
    resp = client.post('/api/chat/', json={'query': 'Explain retrieval', 'enable_rag': True})
    assert resp.status_code == 200
    assert 'data: ' in resp.text
