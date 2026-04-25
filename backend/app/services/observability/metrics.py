from __future__ import annotations

from dataclasses import dataclass, field
from threading import Lock


@dataclass
class MetricsSnapshot:
    total_requests: int = 0
    total_errors: int = 0
    endpoint_counts: dict[str, int] = field(default_factory=dict)


class MetricsRegistry:
    def __init__(self) -> None:
        self._lock = Lock()
        self._snapshot = MetricsSnapshot()

    def record(self, path: str, is_error: bool) -> None:
        with self._lock:
            self._snapshot.total_requests += 1
            self._snapshot.endpoint_counts[path] = self._snapshot.endpoint_counts.get(path, 0) + 1
            if is_error:
                self._snapshot.total_errors += 1

    def export(self) -> dict:
        with self._lock:
            return {
                'total_requests': self._snapshot.total_requests,
                'total_errors': self._snapshot.total_errors,
                'error_rate': (self._snapshot.total_errors / self._snapshot.total_requests) if self._snapshot.total_requests else 0.0,
                'endpoint_counts': dict(self._snapshot.endpoint_counts),
            }


metrics_registry = MetricsRegistry()
