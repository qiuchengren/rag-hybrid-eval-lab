import json
from pathlib import Path
from statistics import mean
from time import perf_counter

import requests


def parse_sse(text: str) -> dict:
    out = {'answer': '', 'confidence': 0.0}
    for line in text.split('\n'):
        if not line.startswith('data: '):
            continue
        payload = line.replace('data: ', '').strip()
        if payload == '[DONE]':
            continue
        obj = json.loads(payload)
        if obj.get('type') == 'answer':
            out['answer'] = obj.get('content', '')
        if obj.get('type') == 'quality':
            out['confidence'] = float(obj.get('content', {}).get('confidence', 0.0))
    return out


def run_once(base_url: str, mode: str, dataset: list[dict]) -> dict:
    payload = {
        'llm_provider': 'ollama',
        'llm_model': 'llama3.1',
        'embedding_provider': 'ollama',
        'embedding_model': 'nomic-embed-text',
        'provider_max_retries': 1,
        'request_timeout_seconds': 10.0,
        'storage_backend': mode,
        'qdrant_collection': 'rag_documents',
    }
    requests.post(f'{base_url}/api/settings/runtime', json=payload, timeout=30).raise_for_status()

    recalls: list[float] = []
    confidences: list[float] = []
    retrieval_ms: list[float] = []

    for item in dataset:
        q = item['question']
        t0 = perf_counter()
        rr = requests.post(f'{base_url}/api/retrieval/', json={'query': q, 'top_k': 3}, timeout=30)
        retrieval_ms.append((perf_counter() - t0) * 1000)
        rr.raise_for_status()

        chat = requests.post(f'{base_url}/api/chat/', json={'query': q, 'enable_rag': True}, timeout=30)
        chat.raise_for_status()
        parsed = parse_sse(chat.text)
        answer = parsed['answer'].lower()
        hits = sum(1 for k in item['keywords'] if k.lower() in answer)
        recalls.append(hits / max(1, len(item['keywords'])))
        confidences.append(parsed['confidence'])

    return {
        'mode': mode,
        'avg_keyword_recall': round(mean(recalls), 3),
        'avg_confidence': round(mean(confidences), 3),
        'avg_retrieval_latency_ms': round(mean(retrieval_ms), 2),
    }


def main() -> None:
    base_url = 'http://localhost:8000'
    dataset = json.loads(Path('eval/benchmark_questions.json').read_text(encoding='utf-8'))
    memory_result = run_once(base_url, 'memory', dataset)
    external_result = run_once(base_url, 'external', dataset)

    report = {
        'memory': memory_result,
        'external': external_result,
        'delta': {
            'recall': round(external_result['avg_keyword_recall'] - memory_result['avg_keyword_recall'], 3),
            'confidence': round(external_result['avg_confidence'] - memory_result['avg_confidence'], 3),
            'retrieval_latency_ms': round(external_result['avg_retrieval_latency_ms'] - memory_result['avg_retrieval_latency_ms'], 2),
        },
    }

    Path('eval/compare_before_after.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    md = [
        '# Memory vs External Comparison',
        '',
        f"- Memory recall: {memory_result['avg_keyword_recall']}",
        f"- External recall: {external_result['avg_keyword_recall']}",
        f"- Delta recall: {report['delta']['recall']}",
        f"- Memory confidence: {memory_result['avg_confidence']}",
        f"- External confidence: {external_result['avg_confidence']}",
        f"- Delta confidence: {report['delta']['confidence']}",
        f"- Memory retrieval latency (ms): {memory_result['avg_retrieval_latency_ms']}",
        f"- External retrieval latency (ms): {external_result['avg_retrieval_latency_ms']}",
        f"- Delta retrieval latency (ms): {report['delta']['retrieval_latency_ms']}",
    ]
    Path('eval/compare_before_after.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
