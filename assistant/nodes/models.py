from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field, ConfigDict

from assistant.nodes.enums import CapabilityType, NodeStatus, NodeType, TransportType


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class NodeCapability(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: CapabilityType
    metadata: dict[str, Any] = Field(default_factory=dict)


class NodeRegistration(BaseModel):
    model_config = ConfigDict(extra="forbid")

    protocol_version: str = Field(default="1.0")
    node_id: str = Field(min_length=3, max_length=128)
    node_type: NodeType
    transport: TransportType
    capabilities: list[CapabilityType] = Field(default_factory=list)
    room: str | None = Field(default=None, max_length=128)
    status: NodeStatus = Field(default=NodeStatus.ONLINE)
    host: str | None = Field(default=None, max_length=255)
    port: int | None = Field(default=None, ge=1, le=65535)
    metadata: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=utc_now)


class NodeHeartbeat(BaseModel):
    model_config = ConfigDict(extra="forbid")

    protocol_version: str = Field(default="1.0")
    node_id: str = Field(min_length=3, max_length=128)
    status: NodeStatus = Field(default=NodeStatus.ONLINE)
    timestamp: datetime = Field(default_factory=utc_now)
    metrics: dict[str, Any] = Field(default_factory=dict)


class NodeStatusEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    protocol_version: str = Field(default="1.0")
    node_id: str = Field(min_length=3, max_length=128)
    status: NodeStatus
    timestamp: datetime = Field(default_factory=utc_now)
    reason: str | None = Field(default=None, max_length=512)


class AudioChunkEnvelope(BaseModel):
    model_config = ConfigDict(extra="forbid")

    protocol_version: str = Field(default="1.0")
    correlation_id: str = Field(default_factory=lambda: str(uuid4()))
    session_id: str = Field(min_length=3, max_length=128)
    node_id: str = Field(min_length=3, max_length=128)
    sequence: int = Field(ge=0)
    codec: str = Field(default="pcm16", min_length=1, max_length=32)
    sample_rate_hz: int = Field(default=16000, ge=8000, le=192000)
    channels: int = Field(default=1, ge=1, le=8)
    timestamp: datetime = Field(default_factory=utc_now)


class SpeakerPlaybackCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")

    protocol_version: str = Field(default="1.0")
    correlation_id: str = Field(default_factory=lambda: str(uuid4()))
    target_node_id: str = Field(min_length=3, max_length=128)
    command: str = Field(default="play_audio", min_length=1, max_length=64)
    format: str = Field(default="wav", min_length=1, max_length=32)
    session_id: str = Field(min_length=3, max_length=128)
    timestamp: datetime = Field(default_factory=utc_now)


class NodeCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")

    protocol_version: str = Field(default="1.0")
    correlation_id: str = Field(default_factory=lambda: str(uuid4()))
    target_node_id: str = Field(min_length=3, max_length=128)
    command: str = Field(min_length=1, max_length=128)
    payload: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=utc_now)
