from __future__ import annotations

from dataclasses import dataclass, field
from time import perf_counter


@dataclass(slots=True)
class VoiceMetrics:
    stt_latency_ms: float = 0.0
    tts_latency_ms: float = 0.0
    total_latency_ms: float = 0.0
    counters: dict[str, int] = field(default_factory=dict)

    def increment(self, key: str) -> None:
        self.counters[key] = self.counters.get(key, 0) + 1

    def as_dict(self) -> dict[str, float]:
        payload: dict[str, float] = {
            "stt_latency_ms": self.stt_latency_ms,
            "tts_latency_ms": self.tts_latency_ms,
            "total_latency_ms": self.total_latency_ms,
        }
        payload.update({key: float(value) for key, value in self.counters.items()})
        return payload


class VoiceTimer:
    def __enter__(self):
        self.started = perf_counter()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.elapsed_ms = round((perf_counter() - self.started) * 1000, 2)
