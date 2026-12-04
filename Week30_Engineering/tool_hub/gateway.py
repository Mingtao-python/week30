"""Validate, authorize, and run approved local tools."""

from concurrent.futures import ThreadPoolExecutor, TimeoutError
from datetime import datetime, timedelta, timezone
import hashlib
import json
import secrets
import uuid
from typing import Any, Callable

from .policy import Actor, PolicyDenied, authorize
from .registry import RegistryError, ToolRegistry
from .spec import ToolSpec, validate_arguments, validate_result

AuditSink = list[dict[str, Any]] | Callable[[dict[str, Any]], None]


class ToolGateway:
    """Perform the final checks before a tool reaches its local handler."""

    def __init__(
        self,
        registry: ToolRegistry,
        audit_sink: AuditSink | None = None,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        self.registry = registry
        self.audit_sink = audit_sink if audit_sink is not None else []
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.pending_confirmations: dict[str, dict[str, Any]] = {}
        self.approved_confirmations: dict[str, dict[str, Any]] = {}

    def _write_audit_entry(
        self,
        actor: Actor,
        tool_name: str,
        version: str,
        decision: str,
        request_id: str,
        error_type: str | None = None,
        arguments: Any = None,
    ) -> None:
        """Record a decision without copying raw arguments into the audit."""
        serialized_arguments = ""
        if arguments is not None:
            serialized_arguments = json.dumps(
                arguments,
                sort_keys=True,
                ensure_ascii=False,
                default=str,
            )

        argument_hash = None
        if serialized_arguments:
            argument_hash = hashlib.sha256(
                serialized_arguments.encode("utf-8")
            ).hexdigest()

        entry = {
            "time": self.clock().isoformat(),
            "request_id": request_id,
            "actor_id": actor.actor_id,
            "role": actor.role,
            "tool": tool_name,
            "version": version,
            "decision": decision,
            "error_type": error_type,
            "argument_sha256": argument_hash,
        }

        if callable(self.audit_sink):
            self.audit_sink(entry)
        else:
            self.audit_sink.append(entry)

    @staticmethod
    def _error_result(
        kind: str,
        request_id: str,
        message: str,
    ) -> dict[str, Any]:
        return {
            "ok": False,
            "kind": kind,
            "request_id": request_id,
            "message": message,
        }

    def _tool_version(self, tool_name: str) -> str:
        try:
            return self.registry.get(tool_name).version
        except RegistryError:
            return "unknown"

    def call(
        self,
        name: str,
        arguments: Any,
        actor: Actor,
        approval_id: str | None = None,
    ) -> dict[str, Any]:
        """Run one tool request and return a predictable result object."""
        request_id = str(uuid.uuid4())

        try:
            spec = self.registry.get(name)
            if spec.status != "approved":
                raise PolicyDenied("tool is not approved")

            authorize(spec, actor)

            validation_errors = validate_arguments(spec, arguments)
            if validation_errors:
                raise ValueError("; ".join(validation_errors))

            exact_call = (
                name,
                json.dumps(arguments, sort_keys=True, ensure_ascii=False),
            )

            if spec.risk == "high" and approval_id is None:
                return self._request_confirmation(
                    spec, actor, exact_call, request_id, arguments
                )

            if spec.risk == "high":
                self._use_approval(approval_id, actor, exact_call)

            return self._run_handler(spec, actor, request_id, arguments)

        except RegistryError as error:
            self._write_audit_entry(
                actor, name, "unknown", "denied", request_id,
                "unknown_tool", arguments,
            )
            return self._error_result(
                "unknown_tool", request_id, str(error)
            )

        except PolicyDenied as error:
            self._write_audit_entry(
                actor, name, self._tool_version(name), "denied",
                request_id, "authorization", arguments,
            )
            return self._error_result(
                "authorization", request_id, str(error)
            )

        except (ValueError, TypeError) as error:
            self._write_audit_entry(
                actor, name, self._tool_version(name), "denied",
                request_id, "invalid_arguments", arguments,
            )
            return self._error_result(
                "invalid_arguments", request_id, str(error)
            )

    def _request_confirmation(
        self,
        spec: ToolSpec,
        actor: Actor,
        exact_call: tuple[str, str],
        request_id: str,
        arguments: Any,
    ) -> dict[str, Any]:
        """Pause a high-risk call until its user confirms the exact request."""
        challenge_id = secrets.token_urlsafe(24)
        self.pending_confirmations[challenge_id] = {
            "actor": actor,
            "call": exact_call,
            "expires": self.clock() + timedelta(minutes=5),
        }

        self._write_audit_entry(
            actor, spec.name, spec.version, "confirmation_required",
            request_id, arguments=arguments,
        )
        return {
            "ok": False,
            "kind": "confirmation_required",
            "request_id": request_id,
            "challenge_id": challenge_id,
            "message": "Review the arguments and confirm this action.",
        }

    def _use_approval(
        self,
        approval_id: str,
        actor: Actor,
        exact_call: tuple[str, str],
    ) -> None:
        """Consume the one-time approval if it matches this caller and request."""
        approval = self.approved_confirmations.pop(approval_id, None)
        is_valid = (
            approval is not None
            and approval["actor"] == actor
            and approval["call"] == exact_call
            and approval["expires"] >= self.clock()
        )
        if not is_valid:
            raise PolicyDenied(
                "approval missing, expired, used, or bound to another call"
            )

    def _run_handler(
        self,
        spec: ToolSpec,
        actor: Actor,
        request_id: str,
        arguments: Any,
    ) -> dict[str, Any]:
        """Call the registered function once, with a bounded wait."""
        executor = ThreadPoolExecutor(max_workers=1)
        future = executor.submit(
            self.registry.handler(spec.name),
            arguments,
        )

        try:
            result = future.result(timeout=spec.timeout_seconds)
        except TimeoutError:
            future.cancel()
            self._write_audit_entry(
                actor, spec.name, spec.version, "denied",
                request_id, "timeout", arguments,
            )
            return self._error_result(
                "timeout", request_id,
                "Call exceeded its time limit and was not retried.",
            )
        except Exception as error:
            self._write_audit_entry(
                actor, spec.name, spec.version, "failed",
                request_id, "execution", arguments,
            )
            return self._error_result(
                "execution", request_id,
                f"Handler failed: {type(error).__name__}",
            )
        finally:
            # Python cannot stop a handler thread that has already started.
            executor.shutdown(wait=False, cancel_futures=True)

        result_errors = validate_result(spec, result)
        if result_errors:
            self._write_audit_entry(
                actor, spec.name, spec.version, "failed",
                request_id, "invalid_tool_result", arguments,
            )
            return self._error_result(
                "invalid_tool_result",
                request_id,
                "Tool result did not match its output contract.",
            )

        self._write_audit_entry(
            actor, spec.name, spec.version, "allowed",
            request_id, arguments=arguments,
        )
        return {
            "ok": True,
            "kind": "complete",
            "request_id": request_id,
            "result": result,
        }

    def approve(
        self,
        challenge_id: str,
        actor: Actor,
        confirmed: bool,
    ) -> dict[str, Any]:
        """Approve or reject one pending request. Challenges cannot be reused."""
        pending = self.pending_confirmations.pop(challenge_id, None)
        request_id = str(uuid.uuid4())

        is_valid = (
            pending is not None
            and pending["actor"] == actor
            and pending["expires"] >= self.clock()
        )
        if not is_valid:
            self._write_audit_entry(
                actor, "confirmation", "1.0.0", "denied",
                request_id, "invalid_confirmation",
            )
            return self._error_result(
                "invalid_confirmation", request_id,
                "Confirmation missing, expired or for another user.",
            )

        if not confirmed:
            self._write_audit_entry(
                actor, "confirmation", "1.0.0", "rejected",
                request_id, "user_rejected",
            )
            return self._error_result(
                "rejected", request_id, "Action cancelled."
            )

        approval_id = secrets.token_urlsafe(24)
        self.approved_confirmations[approval_id] = pending
        tool_name = pending["call"][0]

        self._write_audit_entry(
            actor, tool_name, self._tool_version(tool_name),
            "confirmed", request_id,
        )
        return {
            "ok": True,
            "kind": "approved",
            "approval_id": approval_id,
        }

