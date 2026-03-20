from __future__ import annotations

from assistant.audio.contracts import VoiceTurnRequest
from assistant.audio.gateway import AudioGateway
from assistant.audio.providers import create_audio_gateway, create_stt_provider, create_tts_provider


class VoiceInterface:
    """Thin voice adapter that delegates turn processing to `AudioGateway`."""

    def __init__(self, gateway: AudioGateway | None = None) -> None:
        self.gateway = gateway or create_audio_gateway()
        self._stt = self.gateway.stt
        self._tts = self.gateway.tts

    def transcribe(self, audio_bytes: bytes) -> str:
        return self._stt.transcribe(audio_bytes)

    def speak(self, text: str) -> bytes:
        return self._tts.synthesize(text)

    def handle_audio(self, *, session_id: str, audio_bytes: bytes, target_device_id: str | None = None) -> dict:
        result = self.gateway.process_turn(
            VoiceTurnRequest(
                session_id=session_id,
                audio_bytes=audio_bytes,
                target_device_id=target_device_id,
            )
        )
        return result.to_dict()

    def close_session(self, session_id: str) -> dict[str, object]:
        state = self.gateway.close_session(session_id)
        return {
            "session_id": state.session_id,
            "state": state.stage.value,
            "history": list(state.history),
        }
