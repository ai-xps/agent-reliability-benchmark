"""Strict JSON Schema validation that runs before any tool execution."""

from __future__ import annotations

from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError


class SchemaValidationError(ValueError):
    """Raised when arguments fail the tool schema."""


def validate_arguments(schema: dict[str, Any], arguments: dict[str, Any]) -> None:
    """Reject invalid arguments. Callers must not execute after this raises."""

    try:
        validator = Draft202012Validator(schema)
    except SchemaError as exc:
        raise SchemaValidationError(f"invalid tool schema: {exc.message}") from exc
    errors = sorted(validator.iter_errors(arguments), key=lambda item: list(item.path))
    if errors:
        first = errors[0]
        path = ".".join(str(part) for part in first.path) or "(root)"
        raise SchemaValidationError(f"{path}: {first.message}")
