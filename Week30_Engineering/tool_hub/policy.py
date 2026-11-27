"""Role checks for the local school demonstration."""

from dataclasses import dataclass

from .spec import ROLES, ToolSpec


@dataclass(frozen=True)
class Actor:
    """The demo identity attached to a tool request."""

    actor_id: str
    role: str


class PolicyDenied(PermissionError):
    """Raised when the caller is not allowed to use a tool."""


def authorize(spec: ToolSpec, actor: Actor) -> None:
    """Check that the caller's role is allowed by this tool."""
    if actor.role not in ROLES:
        raise PolicyDenied("unknown role")
    if actor.role not in spec.allowed_roles:
        raise PolicyDenied("role is not allowed for this tool")

