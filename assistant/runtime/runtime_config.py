from __future__ import annotations

import os


class RuntimeConfig:
    @staticmethod
    def listen_timeout_seconds() -> float:
        return float(os.getenv("AVI_LISTEN_TIMEOUT_SECONDS", "8.0"))

    @staticmethod
    def phrase_time_limit_seconds() -> float:
        return float(os.getenv("AVI_PHRASE_TIME_LIMIT_SECONDS", "12.0"))

    @staticmethod
    def microphone_sample_rate() -> int | None:
        value = os.getenv("AVI_MIC_SAMPLE_RATE")
        if value is None or value.strip() == "":
            return None
        return int(value)

    @staticmethod
    def ambient_noise_adjust_seconds() -> float:
        return float(os.getenv("AVI_AMBIENT_ADJUST_SECONDS", "0.8"))

    @staticmethod
    def min_transcript_length() -> int:
        return int(os.getenv("AVI_MIN_TRANSCRIPT_LENGTH", "2"))

    @staticmethod
    def microphone_device_index() -> int | None:
        value = os.getenv("AVI_MIC_DEVICE_INDEX")
        if value is None or value.strip() == "":
            return None
        return int(value)
