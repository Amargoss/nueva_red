from __future__ import annotations

import base64
import json
import os
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class VoiceInterface:
    """Voice interface backed by Deepgram STT and Google TTS REST APIs."""

    def transcribe(self, audio_bytes: bytes) -> str:
        key = os.getenv("DEEPGRAM_API_KEY", "")
        if not key:
            raise RuntimeError("DEEPGRAM_API_KEY not configured")

        query = urlencode({"model": "nova-2", "smart_format": "true"})
        req = Request(
            f"https://api.deepgram.com/v1/listen?{query}",
            data=audio_bytes,
            headers={"Authorization": f"Token {key}", "Content-Type": "audio/wav"},
            method="POST",
        )
        with urlopen(req, timeout=30) as resp:  # nosec
            data = json.loads(resp.read().decode("utf-8"))
        return data["results"]["channels"][0]["alternatives"][0]["transcript"]

    def speak(self, text: str) -> bytes:
        key = os.getenv("GOOGLE_TTS_API_KEY", "")
        if not key:
            raise RuntimeError("GOOGLE_TTS_API_KEY not configured")

        req = Request(
            f"https://texttospeech.googleapis.com/v1/text:synthesize?key={key}",
            data=json.dumps(
                {
                    "input": {"text": text},
                    "voice": {"languageCode": "en-US", "name": "en-US-Standard-C"},
                    "audioConfig": {"audioEncoding": "MP3"},
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(req, timeout=30) as resp:  # nosec
            data = json.loads(resp.read().decode("utf-8"))
        return base64.b64decode(data["audioContent"])
