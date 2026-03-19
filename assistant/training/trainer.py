from __future__ import annotations

"""
Compatibility wrapper.
Do not add new training logic here.
The canonical implementation lives in assistant.learning.trainer.
"""

from assistant.learning.trainer import Trainer

__all__ = ["Trainer"]
