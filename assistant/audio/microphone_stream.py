from __future__ import annotations

import io
import wave

import sounddevice as sd

from assistant.runtime.runtime_config import RuntimeConfig


class MicrophoneStream:
    def listen_once(self) -> bytes | None:
        device_index = RuntimeConfig.microphone_device_index()
        sample_rate = RuntimeConfig.microphone_sample_rate() or 16000
        duration_seconds = RuntimeConfig.phrase_time_limit_seconds()

        try:
            recording = sd.rec(
                int(duration_seconds * sample_rate),
                samplerate=sample_rate,
                channels=1,
                dtype="int16",
                device=device_index,
            )
            sd.wait()

            pcm_bytes = recording.tobytes()
            if not pcm_bytes or len(pcm_bytes) < 10:
                return None

            buffer = io.BytesIO()
            with wave.open(buffer, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)   # int16 = 2 bytes
                wf.setframerate(sample_rate)
                wf.writeframes(pcm_bytes)

            return buffer.getvalue()

        except Exception as exc:
            raise RuntimeError(f"No se pudo grabar desde el micrófono: {exc}") from exc

    def list_microphones(self) -> list[str]:
        devices = sd.query_devices()
        result = []

        for i, dev in enumerate(devices):
            if dev.get("max_input_channels", 0) > 0:
                result.append(f"{i}: {dev['name']}")

        return result
