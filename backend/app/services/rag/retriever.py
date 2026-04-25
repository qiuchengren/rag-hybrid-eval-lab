from __future__ import annotations

from math import sqrt

from app.db.repositories.storage_gateway import storage_gateway
from app.models.schemas import RetrievedDocument


def _dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b, strict=False))


def _norm(a: list[float]) -> float:
    return sqrt(sum(x * x for x in a))


def _cos(a: list[float], b: list[float]) -> float:
    denom = _norm(a) * _norm(b)
    return 0.0 if denom == 0 else _dot(a, b) / denom


class AdaptiveRetriever:
    def decide_weights(self, query: str) -> dict:
        q = query.lower()
        is_fact = any(k in q for k in ['what', 'who', 'define', 'definition'])
        has_relation = any(k in q for k in ['relation', 'impact', 'depends', 'connect'])
        weights = {
            'vector': 0.6 if is_fact else 0.45,
            'keyword': 0.25 if is_fact else 0.35,
            'graph': 0.3 if has_relation else 0.2,
        }
        return {
            'weights': weights,
            'explanation': 'Auto-routed by query intent (fact vs relation).',
        }

    def retrieve(self, query: str, query_vec: list[float], top_k: int = 5) -> tuple[list[RetrievedDocument], dict]:
        decision = self.decide_weights(query)
        vector_hits = storage_gateway.vector_search(query_vec, top_k * 3)
        query_terms = query.lower().split()
        results: list[RetrievedDocument] = []
        for doc in storage_gateway.list_documents():
            doc_id = doc.id
            v_score = vector_hits.get(doc_id, _cos(query_vec, storage_gateway.get_vector(doc_id)))
            k_score = 1.0 if any(token in doc.content.lower() for token in query.lower().split()) else 0.0
            graph_signal = storage_gateway.graph_score(doc_id, query_terms)
            g_score = max(graph_signal, 0.8 if '->' in doc.content or 'relation' in doc.content.lower() else 0.0)
            weights = decision['weights']
            score = v_score * weights['vector'] + k_score * weights['keyword'] + g_score * weights['graph']
            results.append(RetrievedDocument(id=doc_id, text=doc.chunks[0] if doc.chunks else doc.content[:500], score=score, source=doc.filename))
        results.sort(key=lambda x: x.score, reverse=True)
        return results[:top_k], decision


adaptive_retriever = AdaptiveRetriever()
