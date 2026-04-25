import Link from 'next/link';

export default function Home() {
  return (
    <main>
      <h1>RAG Enhanced</h1>
      <p>Fullstack replica with adaptive retrieval and confidence scoring.</p>
      <ul>
        <li><Link href="/chat">Chat</Link></li>
        <li><Link href="/documents">Documents</Link></li>
        <li><Link href="/eval">Evaluation Dashboard</Link></li>
      </ul>
    </main>
  );
}
