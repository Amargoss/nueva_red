from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class VoiceSessionStage(str, Enum):
    IDLE = "idle"
    LISTENING = "listening"
    TRANSCRIBING = "transcribing"
    PROCESSING = "processing"
    SYNTHESIZING = "synthesizing"
    RESPONDING = "responding"
    RECOVERING = "recovering"
    CLOSED = "closed"


@dataclass(slots=True)
class VoiceSessionState:
    session_id: str
    stage: VoiceSessionStage = VoiceSessionStage.IDLE
    silence_streak: int = 0
    turn_count: int = 0
    last_transcript: str = ""
    last_error: str | None = None
    history: list[str] = field(default_factory=list)

    def transition(self, stage: VoiceSessionStage, event: str) -> None:
        self.stage = stage
        self.history.append(event)

    def mark_error(self, error_code: str) -> None:
        self.last_error = error_code
        self.stage = VoiceSessionStage.RECOVERING
        self.history.append(f"error:{error_code}")

    def close(self) -> None:
        self.stage = VoiceSessionStage.CLOSED
        self.history.append("session_closed")
