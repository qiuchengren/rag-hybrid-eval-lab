import fs from 'fs';
import path from 'path';
import Link from 'next/link';

type CompareReport = {
  memory: { avg_keyword_recall: number; avg_confidence: number; avg_retrieval_latency_ms: number };
  external: { avg_keyword_recall: number; avg_confidence: number; avg_retrieval_latency_ms: number };
  delta: { recall: number; confidence: number; retrieval_latency_ms: number };
};

function readReport(): CompareReport | null {
  try {
    const reportPath = path.resolve(process.cwd(), '..', 'eval', 'compare_before_after.json');
    const raw = fs.readFileSync(reportPath, 'utf-8');
    return JSON.parse(raw) as CompareReport;
  } catch {
    return null;
  }
}

export default function EvalPage() {
  const report = readReport();

  return (
    <main>
      <h2>Evaluation Dashboard</h2>
      <p>Source file: <code>eval/compare_before_after.json</code></p>
      {!report ? (
        <p>Report not found. Run <code>python scripts/compare_before_after.py</code> first.</p>
      ) : (
        <div>
          <h3>Memory vs External</h3>
          <ul>
            <li>Memory Recall: {report.memory.avg_keyword_recall}</li>
            <li>External Recall: {report.external.avg_keyword_recall}</li>
            <li>Delta Recall: {report.delta.recall}</li>
            <li>Memory Confidence: {report.memory.avg_confidence}</li>
            <li>External Confidence: {report.external.avg_confidence}</li>
            <li>Delta Confidence: {report.delta.confidence}</li>
            <li>Memory Retrieval Latency (ms): {report.memory.avg_retrieval_latency_ms}</li>
            <li>External Retrieval Latency (ms): {report.external.avg_retrieval_latency_ms}</li>
            <li>Delta Retrieval Latency (ms): {report.delta.retrieval_latency_ms}</li>
          </ul>
        </div>
      )}
      <p><Link href="/">Back to home</Link></p>
    </main>
  );
}
