from __future__ import annotations

from assistant.home.context_manager import HomeContextManager


class HomeWorldModelBridge:
    """
    Puente simple entre el subsistema home y el world model.
    En esta fase trabaja con un store tipo dict para no romper nada.
    """

    def __init__(self, context_manager: HomeContextManager, world_model_store: dict):
        self.context_manager = context_manager
        self.world_model_store = world_model_store

    def sync(self) -> dict:
        rooms = self.context_manager.all_rooms()

        self.world_model_store["home"] = {
            "rooms": {
                room.room_id: {
                    "occupied": room.occupied,
                    "last_event_type": room.last_event_type,
                    "last_updated": room.last_updated.isoformat(),
                    "metadata": room.metadata,
                }
                for room in rooms
            }
        }

        return self.world_model_store
