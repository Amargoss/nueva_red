from __future__ import annotations

from abc import ABC, abstractmethod

from assistant.nodes.models import NodeHeartbeat, NodeRegistration


class BaseNode(ABC):
    @abstractmethod
    def build_registration(self) -> NodeRegistration:
        raise NotImplementedError

    @abstractmethod
    def build_heartbeat(self) -> NodeHeartbeat:
        raise NotImplementedError


class AudioInputNode(BaseNode, ABC):
    @abstractmethod
    def start_audio_stream(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def stop_audio_stream(self) -> None:
        raise NotImplementedError


class SpeakerNode(BaseNode, ABC):
    @abstractmethod
    def play_audio(self, audio_bytes: bytes, audio_format: str = "wav") -> None:
        raise NotImplementedError


class SensorNode(BaseNode, ABC):
    @abstractmethod
    def publish_sensor_event(self, event_type: str, payload: dict) -> None:
        raise NotImplementedError


class CameraNode(BaseNode, ABC):
    @abstractmethod
    def capture_frame(self) -> bytes:
        raise NotImplementedError
