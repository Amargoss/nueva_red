from __future__ import annotations

from time import perf_counter

from assistant.audio.contracts import VoiceTurnRequest, VoiceTurnResult
from assistant.audio.models import AudioChunk
from assistant.audio.session_manager import AudioSessionManager
from assistant.audio.session_state import VoiceSessionStage, VoiceSessionState
from assistant.audio.stt.base import STTProvider
from assistant.audio.stream_processor import AudioStreamProcessor
from assistant.audio.tts.base import TTSProvider
from assistant.audio.vad import SimpleVAD
from assistant.audio.voice_metrics import VoiceMetrics, VoiceTimer


class AudioGateway:
    def __init__(
        self,
        stt: STTProvider,
        tts: TTSProvider,
        *,
        pipeline=None,
        session_manager: AudioSessionManager | None = None,
        vad: SimpleVAD | None = None,
    ):
        self.session_manager = session_manager or AudioSessionManager()
        self.vad = vad or SimpleVAD()
        self.stream_processor = AudioStreamProcessor(self.session_manager, self.vad)
        self.stt = stt
        self.tts = tts
        self.pipeline = pipeline
        self._sessions: dict[str, VoiceSessionState] = {}

    def process_turn(self, request: VoiceTurnRequest) -> VoiceTurnResult:
        state = self._session_for(request.session_id)
        metrics = VoiceMetrics()
        total_started = perf_counter()
        state.transition(VoiceSessionStage.LISTENING, "listening")
        analysis = self.vad.analyze(request.audio_bytes)

        if analysis.is_empty:
            metrics.increment("empty_audio_count")
            state.mark_error("empty_audio")
            metrics.total_latency_ms = round((perf_counter() - total_started) * 1000, 2)
            return VoiceTurnResult(
                session_id=request.session_id,
                state=state.stage.value,
                transcript="",
                response_text="",
                audio_response=b"",
                continue_session=True,
                error_code="empty_audio",
                error_message="No audio bytes were received.",
                metrics=metrics.as_dict(),
                events=tuple(state.history),
            )

        if analysis.is_silence:
            state.silence_streak += 1
            metrics.increment("silence_count")
            if state.silence_streak >= self.vad.repeated_silence_limit:
                state.mark_error("repeated_silence")
                error_code = "repeated_silence"
                error_message = "Repeated silence detected; waiting for a new utterance."
            else:
                state.transition(VoiceSessionStage.LISTENING, "silence_detected")
                error_code = "silence"
                error_message = "Silence detected."
            metrics.total_latency_ms = round((perf_counter() - total_started) * 1000, 2)
            return VoiceTurnResult(
                session_id=request.session_id,
                state=state.stage.value,
                transcript="",
                response_text="",
                audio_response=b"",
                continue_session=True,
                error_code=error_code,
                error_message=error_message,
                metrics=metrics.as_dict(),
                events=tuple(state.history),
            )

        state.silence_streak = 0
        state.transition(VoiceSessionStage.TRANSCRIBING, "speech_detected")
        try:
            with VoiceTimer() as timer:
                transcript = self.stt.transcribe(request.audio_bytes).strip()
            metrics.stt_latency_ms = timer.elapsed_ms
        except Exception as exc:
            metrics.increment("stt_error_count")
            state.mark_error("stt_failed")
            metrics.total_latency_ms = round((perf_counter() - total_started) * 1000, 2)
            return VoiceTurnResult(
                session_id=request.session_id,
                state=state.stage.value,
                transcript="",
                response_text="",
                audio_response=b"",
                continue_session=True,
                error_code="stt_failed",
                error_message=str(exc),
                metrics=metrics.as_dict(),
                events=tuple(state.history),
            )

        if not transcript:
            metrics.increment("empty_transcript_count")
            state.mark_error("empty_transcript")
            metrics.total_latency_ms = round((perf_counter() - total_started) * 1000, 2)
            return VoiceTurnResult(
                session_id=request.session_id,
                state=state.stage.value,
                transcript="",
                response_text="",
                audio_response=b"",
                continue_session=True,
                error_code="empty_transcript",
                error_message="STT returned an empty transcript.",
                metrics=metrics.as_dict(),
                events=tuple(state.history),
            )

        state.last_transcript = transcript
        state.transition(VoiceSessionStage.PROCESSING, "transcript_ready")
        payload = self._process_transcript(transcript, request.target_device_id)
        response_text = str(payload.get("response_text") or payload.get("response") or "")

        state.transition(VoiceSessionStage.SYNTHESIZING, "response_ready")
        try:
            with VoiceTimer() as timer:
                audio_response = self.tts.synthesize(response_text)
            metrics.tts_latency_ms = timer.elapsed_ms
        except Exception as exc:
            metrics.increment("tts_error_count")
            state.mark_error("tts_failed")
            metrics.total_latency_ms = round((perf_counter() - total_started) * 1000, 2)
            return VoiceTurnResult(
                session_id=request.session_id,
                state=state.stage.value,
                transcript=transcript,
                response_text=response_text,
                audio_response=b"",
                continue_session=True,
                error_code="tts_failed",
                error_message=str(exc),
                metrics=metrics.as_dict(),
                events=tuple(state.history),
                payload=payload,
            )

        state.turn_count += 1
        state.transition(VoiceSessionStage.RESPONDING, "response_synthesized")
        metrics.total_latency_ms = round((perf_counter() - total_started) * 1000, 2)
        return VoiceTurnResult(
            session_id=request.session_id,
            state=state.stage.value,
            transcript=transcript,
            response_text=response_text,
            audio_response=audio_response,
            continue_session=True,
            metrics=metrics.as_dict(),
            events=tuple(state.history),
            payload=payload,
        )

    def receive_chunk(self, chunk: AudioChunk) -> bytes | None:
        has_speech = self.stream_processor.process_chunk(chunk)
        if not has_speech:
            state = self._session_for(chunk.session_id)
            state.silence_streak += 1
            if state.silence_streak >= self.vad.repeated_silence_limit:
                state.mark_error("repeated_silence")
            return None

        audio_bytes = self.stream_processor.collect_session_audio(chunk.session_id)
        result = self.process_turn(
            VoiceTurnRequest(
                session_id=chunk.session_id,
                audio_bytes=audio_bytes,
            )
        )
        self.stream_processor.clear_session(chunk.session_id)
        return result.audio_response or None

    def close_session(self, session_id: str) -> VoiceSessionState:
        state = self._session_for(session_id)
        state.close()
        self.stream_processor.clear_session(session_id)
        return state

    def get_session_state(self, session_id: str) -> VoiceSessionState:
        return self._session_for(session_id)

    def _process_transcript(self, transcript: str, target_device_id: str | None) -> dict:
        if self.pipeline is not None and hasattr(self.pipeline, "handle_text"):
            return self.pipeline.handle_text(transcript, target_device_id=target_device_id)
        if self.pipeline is not None and hasattr(self.pipeline, "_process_text"):
            return self.pipeline._process_text(text=transcript, target_device_id=target_device_id)
        return {
            "text": transcript,
            "response_text": self.generate_response(transcript),
            "intent": "voice_fallback",
            "plan": [],
            "action_result": None,
        }

    def _session_for(self, session_id: str) -> VoiceSessionState:
        if session_id not in self._sessions:
            self._sessions[session_id] = VoiceSessionState(session_id=session_id)
        return self._sessions[session_id]

    def generate_response(self, text: str) -> str:
        return f"AVI heard: {text}"
