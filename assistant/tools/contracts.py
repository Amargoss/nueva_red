from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True, frozen=True)
class SchemaValidationIssue:
    field_name: str
    message: str
    expected: str | None = None
    actual: str | None = None


@dataclass(slots=True, frozen=True)
class ToolContract:
    fields: dict[str, type | tuple[type, ...]] = field(default_factory=dict)
    allow_extra: bool = False

    def validate(self, payload: Any) -> list[SchemaValidationIssue]:
        if not isinstance(payload, dict):
            return [
                SchemaValidationIssue(
                    field_name="<root>",
                    message="Payload must be an object.",
                    expected="dict",
                    actual=type(payload).__name__,
                )
            ]

        issues: list[SchemaValidationIssue] = []
        for field_name, expected_type in self.fields.items():
            if field_name not in payload:
                issues.append(
                    SchemaValidationIssue(
                        field_name=field_name,
                        message="Missing required field.",
                        expected=_type_name(expected_type),
                        actual=None,
                    )
                )
                continue

            value = payload[field_name]
            if not isinstance(value, expected_type):
                issues.append(
                    SchemaValidationIssue(
                        field_name=field_name,
                        message="Invalid field type.",
                        expected=_type_name(expected_type),
                        actual=type(value).__name__,
                    )
                )

        if not self.allow_extra:
            unexpected_fields = sorted(set(payload) - set(self.fields))
            for field_name in unexpected_fields:
                issues.append(
                    SchemaValidationIssue(
                        field_name=field_name,
                        message="Unexpected field.",
                        expected=None,
                        actual=type(payload[field_name]).__name__,
                    )
                )

        return issues


def _type_name(expected_type: type | tuple[type, ...]) -> str:
    if isinstance(expected_type, tuple):
        return " | ".join(item.__name__ for item in expected_type)
    return expected_type.__name__
