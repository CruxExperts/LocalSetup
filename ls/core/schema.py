from __future__ import annotations

from collections.abc import Callable
import json
from pathlib import Path
from typing import Any


def validate_json_schema(data: dict[str, Any], schema_path: Path, *, label: str, required: bool = True) -> list[str]:
    return schema_checker(schema_path, required=required)(data, label)


def schema_checker(schema_path: Path, *, required: bool = True) -> Callable[[dict, str], list[str]]:
    """Use one validator for a batch of documents, without caching across calls."""
    if not schema_path.exists():
        return lambda data, label: []
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        return lambda data, label: [f"jsonschema is required to validate {label}"] if required else []
    validator = Draft202012Validator(json.loads(schema_path.read_text(encoding="utf-8")))

    def check(data: dict, label: str) -> list[str]:
        errors = sorted(validator.iter_errors(data), key=lambda error: list(error.path))
        issues: list[str] = []
        for error in errors:
            dotted = ".".join(str(part) for part in error.path) or "<root>"
            issues.append(f"{label} schema validation failed at {dotted}: {error.message}")
        return issues

    return check
