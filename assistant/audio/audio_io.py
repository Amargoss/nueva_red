from __future__ import annotations

import tempfile
import wave
from pathlib import Path


class AudioIO:
    @staticmethod
    def write_wav_bytes(
        audio_bytes: bytes,
        sample_rate: int = 16000,
        channels: int = 1,
        sample_width: int = 2,
    ) -> str:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            path = Path(f.name)

        with wave.open(str(path), "wb") as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(sample_width)
            wf.setframerate(sample_rate)
            wf.writeframes(audio_bytes)

        return str(path)

    @staticmethod
    def play_wav_bytes(
        audio_bytes: bytes,
        sample_rate: int = 16000,
        channels: int = 1,
        sample_width: int = 2,
    ) -> str:
        """
        En esta fase escribe el audio a WAV y devuelve la ruta.
        Más adelante puede reproducirse automáticamente con sounddevice/simpleaudio.
        """
        return AudioIO.write_wav_bytes(
            audio_bytes=audio_bytes,
            sample_rate=sample_rate,
            channels=channels,
            sample_width=sample_width,
        )
