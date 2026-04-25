import json
from pathlib import Path
from statistics import mean
from time import perf_counter

import requests


def parse_sse(text: str) -> dict:
    out = {"answer": "", "confidence": 0.0}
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


def keyword_recall(answer: str, keywords: list[str]) -> float:
    ans = answer.lower()
    hit = sum(1 for k in keywords if k.lower() in ans)
    return hit / max(1, len(keywords))


def run(base_url: str) -> dict:
    questions = json.loads(Path('eval/benchmark_questions.json').read_text(encoding='utf-8'))
    recalls = []
    confidences = []
    retrieval_ms = []
    chat_ms = []

    for item in questions:
        q = item['question']
        t0 = perf_counter()
        r_resp = requests.post(f'{base_url}/api/retrieval/', json={'query': q, 'top_k': 3}, timeout=30)
        retrieval_ms.append((perf_counter() - t0) * 1000)
        r_resp.raise_for_status()

        t1 = perf_counter()
        c_resp = requests.post(f'{base_url}/api/chat/', json={'query': q, 'enable_rag': True}, timeout=30)
        chat_ms.append((perf_counter() - t1) * 1000)
        c_resp.raise_for_status()

        parsed = parse_sse(c_resp.text)
        recalls.append(keyword_recall(parsed['answer'], item['keywords']))
        confidences.append(parsed['confidence'])

    return {
        'sample_size': len(questions),
        'avg_recall_at_keywords': round(mean(recalls), 3),
        'avg_confidence': round(mean(confidences), 3),
        'avg_retrieval_latency_ms': round(mean(retrieval_ms), 2),
        'avg_chat_latency_ms': round(mean(chat_ms), 2),
    }


def write_report(report: dict) -> None:
    lines = [
        '# Benchmark Report',
        '',
        f"- Sample size: {report['sample_size']}",
        f"- Avg keyword recall: {report['avg_recall_at_keywords']}",
        f"- Avg confidence: {report['avg_confidence']}",
        f"- Avg retrieval latency (ms): {report['avg_retrieval_latency_ms']}",
        f"- Avg chat latency (ms): {report['avg_chat_latency_ms']}",
    ]
    Path('eval/benchmark_report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


if __name__ == '__main__':
    result = run('http://localhost:8000')
    print(json.dumps(result, indent=2))
    write_report(result)
