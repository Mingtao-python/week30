"""Tool metadata and the small JSON-schema validator used by the hub."""

from dataclasses import dataclass
import re
from typing import Any

ROLES = {"student", "teacher", "admin"}
RISK_LEVELS = {"low", "medium", "high"}
TOOL_STATES = {"pending", "approved", "blocked"}


@dataclass(frozen=True)
class ToolSpec:
    """Describe a callable tool before it is added to the registry."""

    name: str
    description: str
    version: str
    input_schema: dict[str, Any]
    risk: str
    permission: str
    allowed_roles: frozenset[str]
    status: str = "pending"
    tags: tuple[str, ...] = ()
    timeout_seconds: float = 1.0

    def validate(self) -> None:
        """Reject incomplete or inconsistent tool metadata."""
        if not re.fullmatch(r"[a-z][a-z0-9_]{1,63}", self.name):
            raise ValueError("invalid tool name")
        if not self.description.strip() or not self.version.strip():
            raise ValueError("description and version are required")
        if self.risk not in RISK_LEVELS or self.status not in TOOL_STATES:
            raise ValueError("invalid risk or lifecycle state")
        if not self.permission:
            raise ValueError("permission is required")
        if not self.allowed_roles or not self.allowed_roles <= ROLES:
            raise ValueError("allowed_roles must contain known roles")
        if not 0 < self.timeout_seconds <= 30:
            raise ValueError("timeout must be between 0 and 30 seconds")
        if self.input_schema.get("type") != "object":
            raise ValueError("input schema must describe an object")
        if not isinstance(self.input_schema.get("properties"), dict):
            raise ValueError("input schema properties must be an object")


def validate_value(
    value: Any,
    schema: dict[str, Any],
    path: str = "arguments",
) -> list[str]:
    """Check a value using the subset of JSON Schema used by this project."""
    expected_type = schema.get("type")
    type_checks = {
        "object": lambda item: isinstance(item, dict),
        "array": lambda item: isinstance(item, list),
        "string": lambda item: isinstance(item, str),
        "integer": lambda item: isinstance(item, int) and not isinstance(item, bool),
        "number": lambda item: isinstance(item, (int, float)) and not isinstance(item, bool),
        "boolean": lambda item: isinstance(item, bool),
    }

    check_type = type_checks.get(expected_type)
    if check_type is None:
        return [f"{path}: unsupported schema type"]
    if not check_type(value):
        return [f"{path}: expected {expected_type}"]

    errors: list[str] = []
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: value is not an allowed choice")

    if expected_type == "string":
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{path}: too short")
        if len(value) > schema.get("maxLength", 10000):
            errors.append(f"{path}: too long")
        pattern = schema.get("pattern")
        if pattern and not re.fullmatch(pattern, value):
            errors.append(f"{path}: invalid format")

    if expected_type == "number":
        minimum = schema.get("minimum")
        maximum = schema.get("maximum")
        if minimum is not None and value < minimum:
            errors.append(f"{path}: below minimum")
        if maximum is not None and value > maximum:
            errors.append(f"{path}: above maximum")

    if expected_type == "object":
        properties = schema.get("properties", {})
        for field_name in schema.get("required", []):
            if field_name not in value:
                errors.append(f"{path}.{field_name}: required")
        if schema.get("additionalProperties") is False:
            for field_name in value:
                if field_name not in properties:
                    errors.append(f"{path}.{field_name}: not allowed")
        for field_name, field_schema in properties.items():
            if field_name in value:
                errors.extend(
                    validate_value(
                        value[field_name],
                        field_schema,
                        f"{path}.{field_name}",
                    )
                )

    if expected_type == "array" and "items" in schema:
        for index, item in enumerate(value):
            errors.extend(
                validate_value(item, schema["items"], f"{path}[{index}]")
            )

    return errors


def validate_arguments(spec: ToolSpec, arguments: Any) -> list[str]:
    """Check call arguments against a tool's input schema."""
    return validate_value(arguments, spec.input_schema)

