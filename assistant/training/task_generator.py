from __future__ import annotations

"""
Compatibility wrapper.
Do not add new training logic here.
The canonical implementation lives in assistant.learning.task_generator.
"""

from assistant.learning.task_generator import TaskGenerator

__all__ = ["TaskGenerator"]
