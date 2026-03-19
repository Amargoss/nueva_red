from __future__ import annotations

from assistant.home.command_dispatcher import HomeCommandDispatcher


class HomeSkillBridge:
    """
    Puente simple para que el sistema de skills/planner pueda disparar
    acciones del hogar sin acoplarse al registry directamente.
    """

    def __init__(self, dispatcher: HomeCommandDispatcher):
        self.dispatcher = dispatcher

    def execute(self, action: str, target_device_id: str) -> dict:
        success = self.dispatcher.dispatch(target_device_id, action)

        return {
            "success": success,
            "action": action,
            "target_device_id": target_device_id,
        }
