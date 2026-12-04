"""In-memory tool catalog with a small admin review lifecycle."""

from dataclasses import replace
from typing import Any, Callable

from .spec import ToolSpec

ToolHandler = Callable[[dict[str, Any]], Any]


class RegistryError(ValueError):
    """Raised when a tool cannot be registered, found, or updated."""


class ToolRegistry:
    """Store tool descriptions separately from their executable handlers."""

    ALLOWED_TRANSITIONS = {
        "pending": {"approved", "blocked"},
        "approved": {"blocked"},
        "blocked": {"pending"},
    }

    def __init__(self) -> None:
        self.specs: dict[str, ToolSpec] = {}
        self.handlers: dict[str, ToolHandler] = {}

    def register(self, spec: ToolSpec, handler: ToolHandler) -> None:
        """Add a new tool for review. New tools must start as pending."""
        spec.validate()
        if spec.name in self.specs:
            raise RegistryError(f"duplicate tool: {spec.name}")
        if not callable(handler):
            raise RegistryError("local handler is required")
        if spec.status != "pending":
            raise RegistryError("new tools must start pending")

        self.specs[spec.name] = spec
        self.handlers[spec.name] = handler

    def transition(
        self,
        name: str,
        new_state: str,
        actor_role: str,
    ) -> ToolSpec:
        """Change a tool's state after an admin review."""
        if actor_role != "admin":
            raise RegistryError("only an admin can change registry state")

        current_tool = self.get(name)
        valid_next_states = self.ALLOWED_TRANSITIONS.get(current_tool.status, set())
        if new_state not in valid_next_states:
            raise RegistryError(
                f"invalid state change: {current_tool.status} -> {new_state}"
            )

        updated_tool = replace(current_tool, status=new_state)
        updated_tool.validate()
        self.specs[name] = updated_tool
        return updated_tool

    def get(self, name: str) -> ToolSpec:
        """Look up one tool by its registry name."""
        if name not in self.specs:
            raise RegistryError(f"unknown tool: {name}")
        return self.specs[name]

    def handler(self, name: str) -> ToolHandler:
        """Return the local function for a registered tool."""
        self.get(name)
        return self.handlers[name]

    def list(self, include_nonapproved: bool = False) -> list[ToolSpec]:
        """List approved tools, or every state for an admin review."""
        tools = self.specs.values()
        if not include_nonapproved:
            tools = (tool for tool in tools if tool.status == "approved")
        return sorted(tools, key=lambda tool: tool.name)

    @staticmethod
    def export(spec: ToolSpec) -> dict[str, Any]:
        """Return display metadata without exposing the local handler."""
        return {
            "name": spec.name,
            "description": spec.description,
            "version": spec.version,
            "input_schema": spec.input_schema,
            "output_schema": spec.output_schema,
            "risk": spec.risk,
            "permission": spec.permission,
            "status": spec.status,
        }

