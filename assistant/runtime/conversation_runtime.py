from __future__ import annotations

import uuid

from assistant.audio.contracts import VoiceTurnRequest
from assistant.audio.gateway import AudioGateway
from assistant.core.dialogue_manager import DialogueManager
from assistant.core.pipeline_service import PipelineService
from assistant.core.turn_manager import TurnManager


class ConversationRuntime:
    def __init__(
        self,
        microphone_stream,
        pipeline: PipelineService,
        dialogue_manager: DialogueManager,
        turn_manager: TurnManager,
        audio_gateway: AudioGateway | None = None,
    ) -> None:
        self.microphone_stream = microphone_stream
        self.pipeline = pipeline
        self.dialogue_manager = dialogue_manager
        self.turn_manager = turn_manager
        self.audio_gateway = audio_gateway or AudioGateway(
            pipeline.stt,
            pipeline.tts,
            pipeline=pipeline,
        )
        self._session_id = str(uuid.uuid4())

    def run_once(self, target_device_id: str = "notebook-speaker") -> dict | None:
        self.turn_manager.start_turn()

        try:
            audio_bytes = self.microphone_stream.listen_once()
            result = self.audio_gateway.process_turn(
                VoiceTurnRequest(
                    session_id=self._session_id,
                    audio_bytes=audio_bytes or b"",
                    target_device_id=target_device_id,
                )
            )
            if result.error_code in {"empty_audio", "silence", "repeated_silence", "empty_transcript"}:
                return None
            if result.error_code is not None:
                return result.to_dict()

            transcript = result.transcript.strip()
            if not transcript:
                return None

            self.dialogue_manager.record_user_message(transcript)
            self.dialogue_manager.record_assistant_message(result.response_text)
            payload = result.to_dict()
            payload["text"] = transcript
            return payload
        finally:
            self.turn_manager.end_turn()

    def close(self) -> dict[str, object]:
        state = self.audio_gateway.close_session(self._session_id)
        return {
            "session_id": state.session_id,
            "state": state.stage.value,
            "history": list(state.history),
        }
