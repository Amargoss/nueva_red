from dataclasses import dataclass


@dataclass
class RequestContext:

    session_id: str
    node_id: str
    room: str | None = None
    user_id: str | None = None
    modality: str = "voice"
