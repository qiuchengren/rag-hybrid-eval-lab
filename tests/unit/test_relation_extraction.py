from app.services.ingestion.document_ingestion import extract_relations


def test_extract_relations_arrow_and_verbs() -> None:
    content = 'Search -> Ranking. Retriever relates to Generator. Embedding depends on Context.'
    rels = extract_relations(content)
    assert ('search', 'ranking') in rels
    assert ('retriever', 'generator') in rels
    assert ('embedding', 'context') in rels
