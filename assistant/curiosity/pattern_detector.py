from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from statistics import mean
from typing import Iterable

from assistant.learning.experience_models import ExperienceRecord


@dataclass(slots=True)
class DetectedPattern:
    pattern_type: str
    key: str
    evidence_count: int
    description: str
    confidence: float
    related_record_ids: list[str] = field(default_factory=list)
    metadata: dict[str, float | int | str] = field(default_factory=dict)


class PatternDetector:
    """
    Detecta patrones y anomalías sobre ExperienceRecord.
    """

    def __init__(
        self,
        *,
        min_frequency: int = 3,
        high_latency_ms: float = 1500.0,
        repeated_failure_threshold: int = 2,
    ) -> None:
        self.min_frequency = min_frequency
        self.high_latency_ms = high_latency_ms
        self.repeated_failure_threshold = repeated_failure_threshold

    def detect(self, records: Iterable[ExperienceRecord]) -> list[DetectedPattern]:
        items = list(records)
        if not items:
            return []

        patterns: list[DetectedPattern] = []
        patterns.extend(self._detect_frequent_inputs(items))
        patterns.extend(self._detect_repeated_failures(items))
        patterns.extend(self._detect_high_latency(items))
        patterns.extend(self._detect_repeated_plans(items))
        patterns.extend(self._detect_repeated_tool_chains(items))
        return patterns

    def _detect_frequent_inputs(self, records: list[ExperienceRecord]) -> list[DetectedPattern]:
        groups: dict[str, list[ExperienceRecord]] = defaultdict(list)

        for record in records:
            normalized = record.input_text.strip().lower()
            if normalized:
                groups[normalized].append(record)

        patterns: list[DetectedPattern] = []
        for key, group in groups.items():
            if len(group) >= self.min_frequency:
                patterns.append(
                    DetectedPattern(
                        pattern_type="frequent_input",
                        key=key,
                        evidence_count=len(group),
                        description=f"La entrada '{key}' aparece con frecuencia.",
                        confidence=min(1.0, len(group) / (self.min_frequency + 2)),
                        related_record_ids=[item.record_id for item in group],
                    )
                )

        return patterns

    def _detect_repeated_failures(self, records: list[ExperienceRecord]) -> list[DetectedPattern]:
        failures_by_input: dict[str, list[ExperienceRecord]] = defaultdict(list)

        for record in records:
            if not record.success:
                failures_by_input[record.input_text.strip().lower()].append(record)

        patterns: list[DetectedPattern] = []
        for key, group in failures_by_input.items():
            if len(group) >= self.repeated_failure_threshold:
                patterns.append(
                    DetectedPattern(
                        pattern_type="repeated_failure",
                        key=key,
                        evidence_count=len(group),
                        description=f"La entrada '{key}' falla repetidamente.",
                        confidence=min(1.0, 0.4 + (len(group) * 0.15)),
                        related_record_ids=[item.record_id for item in group],
                    )
                )

        return patterns

    def _detect_high_latency(self, records: list[ExperienceRecord]) -> list[DetectedPattern]:
        with_latency = [record for record in records if record.latency_ms is not None]
        if not with_latency:
            return []

        average_latency = mean(record.latency_ms for record in with_latency)
        threshold = max(self.high_latency_ms, average_latency * 1.5)

        anomalous = [
            record for record in with_latency
            if record.latency_ms is not None and record.latency_ms >= threshold
        ]

        if not anomalous:
            return []

        return [
            DetectedPattern(
                pattern_type="high_latency",
                key="global_latency",
                evidence_count=len(anomalous),
                description="Se detectaron ejecuciones con latencia anormalmente alta.",
                confidence=min(1.0, 0.5 + (len(anomalous) * 0.05)),
                related_record_ids=[item.record_id for item in anomalous],
                metadata={
                    "average_latency_ms": round(average_latency, 2),
                    "threshold_latency_ms": round(threshold, 2),
                },
            )
        ]

    def _detect_repeated_plans(self, records: list[ExperienceRecord]) -> list[DetectedPattern]:
        groups: dict[str, list[ExperienceRecord]] = defaultdict(list)

        for record in records:
            if record.plan_steps:
                key = " > ".join(record.plan_steps)
                groups[key].append(record)

        patterns: list[DetectedPattern] = []
        for key, group in groups.items():
            if len(group) >= self.min_frequency:
                patterns.append(
                    DetectedPattern(
                        pattern_type="repeated_plan",
                        key=key,
                        evidence_count=len(group),
                        description="Se detectó un plan recurrente candidato a optimización.",
                        confidence=min(1.0, 0.45 + (len(group) * 0.08)),
                        related_record_ids=[item.record_id for item in group],
                    )
                )

        return patterns

    def _detect_repeated_tool_chains(self, records: list[ExperienceRecord]) -> list[DetectedPattern]:
        groups: Counter[str] = Counter()
        record_map: dict[str, list[str]] = defaultdict(list)

        for record in records:
            action_result = record.action_result or {}
            used_tools = action_result.get("used_tools", [])
            if not isinstance(used_tools, list) or not used_tools:
                continue

            key = " > ".join(str(tool) for tool in used_tools)
            groups[key] += 1
            record_map[key].append(record.record_id)

        patterns: list[DetectedPattern] = []
        for key, count in groups.items():
            if count >= self.min_frequency:
                patterns.append(
                    DetectedPattern(
                        pattern_type="repeated_tool_chain",
                        key=key,
                        evidence_count=count,
                        description="Se detectó una cadena de tools recurrente.",
                        confidence=min(1.0, 0.5 + (count * 0.07)),
                        related_record_ids=record_map[key],
                    )
                )

        return patterns
