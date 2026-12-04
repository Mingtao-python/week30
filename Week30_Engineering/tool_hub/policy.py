"""Role checks for the local school demonstration."""

from dataclasses import dataclass

from .spec import ROLES, ToolSpec


@dataclass(frozen=True)
class Actor:
    """The demo identity attached to a tool request."""

    actor_id: str
    role: str
    scopes: frozenset[str] = frozenset()


class PolicyDenied(PermissionError):
    """Raised when the caller is not allowed to use a tool."""


def authorize(spec: ToolSpec, actor: Actor) -> None:
    """Check both the caller's role and the required permission scope."""
    if actor.role not in ROLES:
        raise PolicyDenied("unknown role")
    if actor.role not in spec.allowed_roles:
        raise PolicyDenied("role is not allowed for this tool")
    if spec.permission not in actor.scopes:
        raise PolicyDenied("required permission scope is missing")

