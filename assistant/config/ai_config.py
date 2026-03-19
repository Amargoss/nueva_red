from __future__ import annotations
import os


class AIConfig:

    @staticmethod
    def perception_provider() -> str:
        return os.getenv("AVI_PERCEPTION_PROVIDER", "mock")

    @staticmethod
    def planner_provider() -> str:
        return os.getenv("AVI_PLANNER_PROVIDER", "mock")

    @staticmethod
    def reflection_provider() -> str:
        return os.getenv("AVI_REFLECTION_PROVIDER", "mock")
