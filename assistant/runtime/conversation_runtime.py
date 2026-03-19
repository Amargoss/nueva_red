from __future__ import annotations

from assistant.audio.microphone_stream import MicrophoneStream
from assistant.core.dialogue_manager import DialogueManager
from assistant.core.pipeline_service import PipelineService
from assistant.core.turn_manager import TurnManager
from assistant.runtime.runtime_config import RuntimeConfig


class ConversationRuntime:
    def __init__(
        self,
        microphone_stream: MicrophoneStream,
        pipeline: PipelineService,
        dialogue_manager: DialogueManager,
        turn_manager: TurnManager,
    ) -> None:
        self.microphone_stream = microphone_stream
        self.pipeline = pipeline
        self.dialogue_manager = dialogue_manager
        self.turn_manager = turn_manager

    def run_once(self, target_device_id: str = "notebook-speaker") -> dict | None:
        self.turn_manager.start_turn()

        try:
            audio_bytes = self.microphone_stream.listen_once()
            if not audio_bytes:
                return None

            result = self.pipeline.handle_audio(audio_bytes, target_device_id)

            transcript = result.get("text", "").strip()
            if len(transcript) < RuntimeConfig.min_transcript_length():
                return None

            self.dialogue_manager.record_user_message(result["text"])
            self.dialogue_manager.record_assistant_message(result["response_text"])

            return result
        finally:
            self.turn_manager.end_turn()
