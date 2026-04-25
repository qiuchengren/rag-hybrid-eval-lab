from __future__ import annotations

from dataclasses import asdict

from neo4j import GraphDatabase
from pymongo import MongoClient
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, PointStruct, VectorParams

from app.core.settings import settings
from app.db.in_memory import store
from app.models.entities import StoredDocument


class StorageGateway:
    def __init__(self) -> None:
        self._mode = settings.storage_backend
        self._mongo_client = None
        self._mongo_collection = None
        self._qdrant_client = None
        self._neo4j_driver = None
        if self._mode == 'external':
            try:
                self._mongo_client = MongoClient(settings.mongo_uri, serverSelectionTimeoutMS=1000)
                self._mongo_collection = self._mongo_client[settings.mongo_db]['documents']
                self._qdrant_client = QdrantClient(url=settings.qdrant_url, timeout=2)
                self._qdrant_client.recreate_collection(
                    collection_name=settings.qdrant_collection,
                    vectors_config=VectorParams(size=3, distance=Distance.COSINE),
                )
                self._neo4j_driver = GraphDatabase.driver(
                    settings.neo4j_uri,
                    auth=(settings.neo4j_user, settings.neo4j_password),
                )
            except Exception:  # noqa: BLE001
                self._mode = 'memory'

    @property
    def mode(self) -> str:
        return self._mode

    def save_document(self, doc: StoredDocument, vector: list[float] | None) -> None:
        if self._mode == 'external' and self._mongo_collection is not None:
            payload = asdict(doc)
            payload['vector'] = vector or [0.0, 0.0, 0.0]
            self._mongo_collection.update_one({'id': doc.id}, {'$set': payload}, upsert=True)
            if self._qdrant_client is not None:
                self._qdrant_client.upsert(
                    collection_name=settings.qdrant_collection,
                    points=[
                        PointStruct(
                            id=doc.id,
                            vector=payload['vector'],
                            payload={'id': doc.id, 'filename': doc.filename},
                        )
                    ],
                )
            return
        store.documents[doc.id] = doc
        if vector:
            store.vectors[doc.id] = vector

    def list_documents(self) -> list[StoredDocument]:
        if self._mode == 'external' and self._mongo_collection is not None:
            rows = list(self._mongo_collection.find({}, {'_id': 0}))
            return [StoredDocument(id=r['id'], filename=r['filename'], content=r['content'], chunks=r.get('chunks', [])) for r in rows]
        return list(store.documents.values())

    def get_vector(self, doc_id: str) -> list[float]:
        if self._mode == 'external' and self._mongo_collection is not None:
            row = self._mongo_collection.find_one({'id': doc_id}, {'_id': 0, 'vector': 1})
            if row and isinstance(row.get('vector'), list):
                return [float(x) for x in row['vector'][:3]]
            return [0.0, 0.0, 0.0]
        return store.vectors.get(doc_id, [0.0, 0.0, 0.0])

    def vector_search(self, query_vec: list[float], limit: int) -> dict[str, float]:
        if self._mode == 'external' and self._qdrant_client is not None:
            hits = self._qdrant_client.search(
                collection_name=settings.qdrant_collection,
                query_vector=query_vec,
                limit=limit,
                with_payload=True,
            )
            return {str(hit.id): float(hit.score) for hit in hits}

        scores: dict[str, float] = {}
        for doc_id, vec in store.vectors.items():
            dot = sum(a * b for a, b in zip(query_vec, vec, strict=False))
            q_norm = sum(a * a for a in query_vec) ** 0.5
            v_norm = sum(a * a for a in vec) ** 0.5
            scores[doc_id] = 0.0 if q_norm == 0 or v_norm == 0 else dot / (q_norm * v_norm)
        return dict(sorted(scores.items(), key=lambda item: item[1], reverse=True)[:limit])

    def save_relations(self, doc_id: str, relations: list[tuple[str, str]]) -> None:
        if self._mode == 'external' and self._neo4j_driver is not None:
            with self._neo4j_driver.session() as session:
                for source, target in relations:
                    session.run(
                        """
                        MERGE (s:Concept {name: $source})
                        MERGE (t:Concept {name: $target})
                        MERGE (s)-[r:RELATES {doc_id: $doc_id}]->(t)
                        """,
                        source=source,
                        target=target,
                        doc_id=doc_id,
                    )
            return
        store.relations[doc_id] = relations

    def graph_score(self, doc_id: str, query_terms: list[str]) -> float:
        lowered_terms = [term.lower() for term in query_terms if term]
        if self._mode == 'external' and self._neo4j_driver is not None:
            with self._neo4j_driver.session() as session:
                result = session.run(
                    """
                    MATCH (s:Concept)-[r:RELATES {doc_id: $doc_id}]->(t:Concept)
                    RETURN s.name AS source, t.name AS target
                    """,
                    doc_id=doc_id,
                )
                pairs = [(record["source"], record["target"]) for record in result]
            if not pairs:
                return 0.0
            matches = sum(
                1
                for source, target in pairs
                if any(term in source.lower() or term in target.lower() for term in lowered_terms)
            )
            return matches / len(pairs)

        pairs = store.relations.get(doc_id, [])
        if not pairs:
            return 0.0
        matches = sum(
            1
            for source, target in pairs
            if any(term in source.lower() or term in target.lower() for term in lowered_terms)
        )
        return matches / len(pairs)


storage_gateway = StorageGateway()
