from __future__ import annotations


class CognitiveKernelError(Exception):
    """Base exception for cognitive kernel errors."""


class ShadowObservationError(CognitiveKernelError):
    """Raised when a shadow observation cannot be recorded safely."""
