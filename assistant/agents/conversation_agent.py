from __future__ import annotations

from collections import Counter
import re


class ConversationAgent:
    INTENT_KEYWORDS = {
        "email": {"email", "mail", "send", "inbox", "message"},
        "document": {"pdf", "document", "file", "extract", "read"},
        "research": {"search", "research", "find", "lookup", "web", "investigate"},
    }

    def _tokens(self, text: str) -> set[str]:
        return set(re.findall(r"[a-zA-Z0-9_]+", text.lower()))

    def interpret(self, message: str) -> dict:
        tokens = self._tokens(message)
        scores = Counter()
        for intent, kws in self.INTENT_KEYWORDS.items():
            overlap = len(tokens & kws)
            if overlap:
                scores[intent] += overlap
        intent = scores.most_common(1)[0][0] if scores else "research"
        confidence = float(scores[intent] / max(len(tokens), 1)) if scores else 0.25
        return {"intent": intent, "confidence": round(confidence, 3), "entities": {"raw": message, "tokens": list(tokens)}}
