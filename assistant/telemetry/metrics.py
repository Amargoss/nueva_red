from __future__ import annotations

from collections import defaultdict
from contextlib import contextmanager
import time
from typing import Iterator


class Metrics:
    def __init__(self) -> None:
        self.counters = defaultdict(int)
        self.gauges: dict[str, float] = {}
        self.histograms: dict[str, list[float]] = defaultdict(list)

    def inc(self, key: str, value: int = 1) -> None:
        self.counters[key] += value

    def set_gauge(self, key: str, value: float) -> None:
        self.gauges[key] = value

    def observe(self, key: str, value: float) -> None:
        self.histograms[key].append(value)

    @contextmanager
    def timer(self, key: str) -> Iterator[None]:
        start = time.perf_counter()
        try:
            yield
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            self.observe(key, elapsed_ms)

    def _p(self, values: list[float], pct: float) -> float:
        if not values:
            return 0.0
        sorted_values = sorted(values)
        idx = int((len(sorted_values) - 1) * pct)
        return sorted_values[idx]

    def snapshot(self) -> dict:
        histogram_stats = {}
        for key, values in self.histograms.items():
            if not values:
                continue
            histogram_stats[key] = {
                "count": len(values),
                "min": min(values),
                "max": max(values),
                "avg": sum(values) / len(values),
                "p50": self._p(values, 0.5),
                "p95": self._p(values, 0.95),
            }
        return {
            "counters": dict(self.counters),
            "gauges": dict(self.gauges),
            "histograms": histogram_stats,
        }


metrics = Metrics()
