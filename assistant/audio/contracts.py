from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True, frozen=True)
class VoiceTurnRequest:
    session_id: str
    audio_bytes: bytes
    target_device_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True, frozen=True)
class VoiceTurnResult:
    session_id: str
    state: str
    transcript: str
    response_text: str
    audio_response: bytes
    continue_session: bool
    error_code: str | None = None
    error_message: str | None = None
    metrics: dict[str, float] = field(default_factory=dict)
    events: tuple[str, ...] = ()
    payload: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "state": self.state,
            "transcript": self.transcript,
            "response_text": self.response_text,
            "audio_response": self.audio_response,
            "continue_session": self.continue_session,
            "error_code": self.error_code,
            "error_message": self.error_message,
            "metrics": dict(self.metrics),
            "events": list(self.events),
            "payload": dict(self.payload),
        }
