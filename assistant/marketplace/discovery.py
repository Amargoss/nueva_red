from __future__ import annotations

from collections import Counter
import math
import re

from assistant.config.models import SkillDescriptor


class SkillDiscovery:
    """Semantic-ish skill discovery using token vectors and weighted field signals."""

    _token_pattern = re.compile(r"[a-zA-Z0-9_]+")

    def _normalize(self, text: str) -> list[str]:
        return [t.lower() for t in self._token_pattern.findall(text)]

    def _vectorize(self, text: str) -> Counter:
        return Counter(self._normalize(text))

    def _cosine(self, a: Counter, b: Counter) -> float:
        if not a or not b:
            return 0.0
        dot = sum(a[token] * b[token] for token in (set(a) & set(b)))
        norm_a = math.sqrt(sum(v * v for v in a.values()))
        norm_b = math.sqrt(sum(v * v for v in b.values()))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)

    def _skill_text(self, descriptor: SkillDescriptor) -> str:
        return " ".join(
            [
                descriptor.name,
                descriptor.description,
                " ".join(descriptor.tags),
                " ".join(descriptor.permissions),
            ]
        )

    def _field_bonus(self, query: str, descriptor: SkillDescriptor) -> float:
        q = query.lower()
        bonus = 0.0
        if q in descriptor.name.lower():
            bonus += 0.5
        if q in descriptor.description.lower():
            bonus += 0.35
        if any(q in tag.lower() for tag in descriptor.tags):
            bonus += 0.25
        return bonus

    def rank(self, query: str, skills: list[SkillDescriptor]) -> list[tuple[SkillDescriptor, float]]:
        q_vec = self._vectorize(query)
        ranked: list[tuple[SkillDescriptor, float]] = []
        for skill in skills:
            semantic_score = self._cosine(q_vec, self._vectorize(self._skill_text(skill)))
            score = semantic_score + self._field_bonus(query, skill)
            ranked.append((skill, score))
        ranked.sort(key=lambda item: item[1], reverse=True)
        return ranked

    def search(self, query: str, skills: list[SkillDescriptor], threshold: float = 0.08) -> list[SkillDescriptor]:
        ranked = self.rank(query, skills)
        selected = [skill for skill, score in ranked if score >= threshold]
        if selected:
            return selected
        return [skill for skill, _ in ranked[:3]]
