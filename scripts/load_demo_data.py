import requests


DOCS = [
    (
        'rag_basics.txt',
        'RAG relates to retrieval. Retriever depends on embedding. Search -> Ranking. Ranking -> Answering.',
    ),
    (
        'graph_signal.txt',
        'Graph retrieval connects entities. EntityA relates to EntityB. EntityB affects EntityC.',
    ),
    (
        'confidence_note.txt',
        'Grounded answers depend on evidence quality and source coverage for reliable confidence scoring.',
    ),
]


def main() -> None:
    base_url = 'http://localhost:8000'
    for filename, content in DOCS:
        resp = requests.post(
            f'{base_url}/api/documents/upload',
            files={'file': (filename, content.encode('utf-8'))},
            timeout=30,
        )
        resp.raise_for_status()
        payload = resp.json()
        print(f"uploaded {filename}: {payload['document_id']}")


if __name__ == '__main__':
    main()
