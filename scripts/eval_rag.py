import argparse
import json
from statistics import mean
from time import perf_counter

import requests


def run_eval(base_url: str, queries: list[str]) -> dict:
    retrieval_latencies = []
    chat_latencies = []
    confidences = []

    for q in queries:
        t0 = perf_counter()
        r = requests.post(f'{base_url}/api/retrieval/', json={'query': q, 'top_k': 3}, timeout=30)
        retrieval_latencies.append((perf_counter() - t0) * 1000)
        r.raise_for_status()

        t1 = perf_counter()
        c = requests.post(f'{base_url}/api/chat/', json={'query': q, 'enable_rag': True}, timeout=30)
        chat_latencies.append((perf_counter() - t1) * 1000)
        c.raise_for_status()

        conf = 0.0
        for line in c.text.split('\n'):
            if line.startswith('data: ') and '"type": "quality"' in line:
                payload = json.loads(line.replace('data: ', '').strip())
                conf = float(payload['content'].get('confidence', 0.0))
        confidences.append(conf)

    return {
        'queries': len(queries),
        'retrieval_avg_ms': round(mean(retrieval_latencies), 2),
        'chat_avg_ms': round(mean(chat_latencies), 2),
        'avg_confidence': round(mean(confidences), 3),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description='Simple RAG evaluation runner')
    parser.add_argument('--base-url', default='http://localhost:8000')
    args = parser.parse_args()

    queries = [
        'What is retrieval augmented generation?',
        'How does adaptive retrieval weighting work?',
        'Explain relation between context and confidence.',
    ]
    report = run_eval(args.base_url, queries)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
