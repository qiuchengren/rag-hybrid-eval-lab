'use client';

import { FormEvent, useState } from 'react';

const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://localhost:8000';

type Source = { id: string; text: string; score: number; source: string };

export default function ChatPage() {
  const [query, setQuery] = useState('');
  const [answer, setAnswer] = useState('');
  const [sources, setSources] = useState<Source[]>([]);
  const [confidence, setConfidence] = useState<number | null>(null);
  const [warnings, setWarnings] = useState<string[]>([]);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setAnswer('');
    setSources([]);
    setWarnings([]);

    const res = await fetch(`${apiBase}/api/chat/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, enable_rag: true }),
    });

    const text = await res.text();
    const lines = text.split('\n').filter((line) => line.startsWith('data: '));
    for (const line of lines) {
      const payload = line.replace('data: ', '').trim();
      if (payload === '[DONE]') continue;
      const obj = JSON.parse(payload);
      if (obj.type === 'answer') setAnswer(obj.content);
      if (obj.type === 'sources') setSources(obj.content);
      if (obj.type === 'quality') {
        setConfidence(obj.content.confidence);
        setWarnings(obj.content.grounding_warnings || []);
      }
    }
  }

  return (
    <main>
      <h2>Chat with RAG</h2>
      <form onSubmit={onSubmit}>
        <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Ask a question" style={{ width: 520, marginRight: 8 }} />
        <button type="submit">Send</button>
      </form>
      <p><strong>Answer:</strong> {answer}</p>
      <p><strong>Confidence:</strong> {confidence ?? 'N/A'}</p>
      {warnings.length > 0 && <p><strong>Warnings:</strong> {warnings.join('; ')}</p>}
      <h3>Sources</h3>
      <ul>{sources.map((s) => <li key={s.id}>{s.source} ({s.score.toFixed(2)}): {s.text}</li>)}</ul>
    </main>
  );
}
