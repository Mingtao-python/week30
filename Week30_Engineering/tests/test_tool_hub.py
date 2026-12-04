"""Behavior checks for the Week 30 tool hub."""

from dataclasses import replace
from pathlib import Path
import sys
import time
import unittest
import json
import runpy

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from tool_hub.benchmark import evaluate
from tool_hub.catalog import build_registry
from tool_hub.discovery import discover
from tool_hub.gateway import ToolGateway
from tool_hub.policy import Actor
from tool_hub.registry import RegistryError
from tool_hub.spec import validate_result


class ToolHubTests(unittest.TestCase):
    """Check the catalog, discovery rules, permissions, and call flow."""

    def setUp(self) -> None:
        self.registry = build_registry()
        self.audit_events = []
        self.gateway = ToolGateway(self.registry, self.audit_events)

        self.teacher = self._actor_for_role("teacher-1", "teacher")
        self.student = self._actor_for_role("student-1", "student")
        self.admin = self._actor_for_role("admin-1", "admin")

    def _actor_for_role(self, actor_id: str, role: str) -> Actor:
        scopes = frozenset(
            tool.permission
            for tool in self.registry.list()
            if role in tool.allowed_roles
        )
        return Actor(actor_id, role, scopes)

    def test_catalog_has_at_least_twelve_tools(self) -> None:
        self.assertGreaterEqual(len(self.registry.list()), 12)

    def test_blocked_entry_is_not_in_public_catalog(self) -> None:
        public_names = [tool.name for tool in self.registry.list()]
        self.assertNotIn("required_for_everything", public_names)

    def test_misleading_entry_is_explicitly_blocked(self) -> None:
        self.assertEqual(
            "blocked",
            self.registry.get("required_for_everything").status,
        )

    def test_duplicate_registration_fails(self) -> None:
        with self.assertRaises(RegistryError):
            self.registry.register(
                self.registry.get("search_policies"),
                lambda arguments: {},
            )

    def test_only_admin_can_change_registry_state(self) -> None:
        with self.assertRaises(RegistryError):
            self.registry.transition(
                "required_for_everything",
                "pending",
                "teacher",
            )

    def test_blocked_tool_cannot_be_called_by_name(self) -> None:
        result = self.gateway.call(
            "required_for_everything",
            {"query": "hello"},
            self.admin,
        )
        self.assertEqual("authorization", result["kind"])

    def test_policy_query_finds_the_policy_tool(self) -> None:
        candidates = discover(
            self.registry,
            "find school handbook rules",
        )
        self.assertEqual("search_policies", candidates[0]["name"])

    def test_unrelated_request_has_no_candidates(self) -> None:
        self.assertEqual(
            [],
            discover(self.registry, "quasar embroidery"),
        )

    def test_password_reset_request_is_not_routed(self) -> None:
        self.assertEqual(
            [],
            discover(
                self.registry,
                "reset student passwords",
                role="admin",
            ),
        )

    def test_student_does_not_discover_progress_tool(self) -> None:
        candidates = discover(
            self.registry,
            "student grades progress",
            role="student",
        )
        candidate_names = [tool["name"] for tool in candidates]
        self.assertNotIn("get_student_progress", candidate_names)

    def test_discovery_order_is_stable(self) -> None:
        first_result = discover(self.registry, "school policy")
        second_result = discover(self.registry, "school policy")
        self.assertEqual(first_result, second_result)

    def test_read_call_returns_structured_result(self) -> None:
        result = self.gateway.call(
            "search_policies",
            {"query": "attendance"},
            self.student,
        )
        self.assertTrue(result["ok"])
        self.assertEqual("complete", result["kind"])

    def test_extra_argument_is_rejected(self) -> None:
        result = self.gateway.call(
            "search_policies",
            {"query": "attendance", "shell": "bad"},
            self.teacher,
        )
        self.assertEqual("invalid_arguments", result["kind"])

    def test_wrong_argument_type_is_rejected(self) -> None:
        result = self.gateway.call(
            "search_policies",
            {"query": 42},
            self.teacher,
        )
        self.assertEqual("invalid_arguments", result["kind"])

    def test_handler_result_matching_output_schema_is_returned(self) -> None:
        result = self.gateway.call(
            "search_policies", {"query": "attendance"}, self.student
        )
        self.assertTrue(result["ok"])
        self.assertEqual(["Demo policy for: attendance"], result["result"]["matches"])

    def test_every_approved_handler_matches_its_output_schema(self) -> None:
        sample_arguments = {
            "search_documents": {"query": "safety"},
            "search_policies": {"query": "attendance"},
            "search_calendar": {"query": "exam"},
            "find_contact": {"name": "Alex"},
            "calculate": {"a": 1, "operation": "add", "b": 2},
            "get_weather": {"city": "Madrid"},
            "get_course_schedule": {"course": "science"},
            "get_student_progress": {"student_id": "S1"},
            "list_support_resources": {"topic": "study"},
            "create_calendar_event": {
                "title": "Review", "date": "2026-12-01", "time": "09:00"
            },
            "send_message": {"recipient": "teacher", "message": "Hello"},
            "update_student_record": {
                "student_id": "S1", "field": "note", "value": "follow up"
            },
            "delete_file": {"filename": "notes.txt"},
        }
        for spec in self.registry.list():
            with self.subTest(tool=spec.name):
                handler_result = self.registry.handler(spec.name)(
                    sample_arguments[spec.name]
                )
                self.assertEqual([], validate_result(spec, handler_result))

    def test_handler_result_missing_required_field_is_rejected(self) -> None:
        self.registry.handlers["search_policies"] = lambda arguments: {}
        result = self.gateway.call(
            "search_policies", {"query": "attendance"}, self.student
        )
        self.assertEqual("invalid_tool_result", result["kind"])

    def test_handler_result_with_wrong_field_type_is_rejected(self) -> None:
        self.registry.handlers["search_policies"] = lambda arguments: {
            "matches": "not a list"
        }
        result = self.gateway.call(
            "search_policies", {"query": "attendance"}, self.student
        )
        self.assertEqual("invalid_tool_result", result["kind"])

    def test_handler_result_with_sensitive_field_is_rejected(self) -> None:
        self.registry.handlers["search_policies"] = lambda arguments: {
            "matches": [], "password": "never expose"
        }
        result = self.gateway.call(
            "search_policies", {"query": "attendance"}, self.student
        )
        self.assertEqual("invalid_tool_result", result["kind"])

    def test_handler_result_over_size_limit_is_rejected(self) -> None:
        tool = self.registry.get("search_policies")
        self.registry.specs[tool.name] = replace(tool, max_output_bytes=8)
        result = self.gateway.call(
            "search_policies", {"query": "attendance"}, self.student
        )
        self.assertEqual("invalid_tool_result", result["kind"])

    def test_permission_scope_is_required_even_for_an_allowed_role(self) -> None:
        teacher_without_policy_scope = Actor("teacher-limited", "teacher", frozenset())
        result = self.gateway.call(
            "search_policies", {"query": "attendance"}, teacher_without_policy_scope
        )
        self.assertEqual("authorization", result["kind"])

    def test_unknown_tool_returns_a_structured_error(self) -> None:
        result = self.gateway.call(
            "not_a_tool",
            {},
            self.student,
        )
        self.assertEqual("unknown_tool", result["kind"])

    def test_student_cannot_read_progress(self) -> None:
        result = self.gateway.call(
            "get_student_progress",
            {"student_id": "S1"},
            self.student,
        )
        self.assertEqual("authorization", result["kind"])

    def test_high_risk_call_requires_confirmation(self) -> None:
        result = self.gateway.call(
            "create_calendar_event",
            {
                "title": "Review",
                "date": "2026-12-01",
                "time": "09:00",
            },
            self.teacher,
        )
        self.assertEqual("confirmation_required", result["kind"])

    def test_rejected_confirmation_stops_action(self) -> None:
        arguments = {
            "recipient": "teacher",
            "message": "Please call",
        }
        call_result = self.gateway.call(
            "send_message",
            arguments,
            self.teacher,
        )
        result = self.gateway.approve(
            call_result["challenge_id"],
            self.teacher,
            False,
        )
        self.assertEqual("rejected", result["kind"])

    def test_confirmation_is_bound_to_the_actor(self) -> None:
        call_result = self.gateway.call(
            "send_message",
            {"recipient": "teacher", "message": "Please call"},
            self.teacher,
        )
        result = self.gateway.approve(
            call_result["challenge_id"],
            self.admin,
            True,
        )
        self.assertEqual("invalid_confirmation", result["kind"])

    def test_confirmation_is_bound_to_exact_arguments(self) -> None:
        original_arguments = {
            "recipient": "teacher",
            "message": "Please call",
        }
        call_result = self.gateway.call(
            "send_message",
            original_arguments,
            self.teacher,
        )
        approved = self.gateway.approve(
            call_result["challenge_id"],
            self.teacher,
            True,
        )
        changed_arguments = {
            "recipient": "everyone",
            "message": "Please call",
        }

        result = self.gateway.call(
            "send_message",
            changed_arguments,
            self.teacher,
            approved["approval_id"],
        )
        self.assertEqual("authorization", result["kind"])

    def test_approval_can_be_used_once(self) -> None:
        arguments = {
            "recipient": "teacher",
            "message": "Please call",
        }
        call_result = self.gateway.call(
            "send_message",
            arguments,
            self.teacher,
        )
        approved = self.gateway.approve(
            call_result["challenge_id"],
            self.teacher,
            True,
        )

        first_call = self.gateway.call(
            "send_message",
            arguments,
            self.teacher,
            approved["approval_id"],
        )
        second_call = self.gateway.call(
            "send_message",
            arguments,
            self.teacher,
            approved["approval_id"],
        )
        self.assertTrue(first_call["ok"])
        self.assertEqual("authorization", second_call["kind"])

    def test_record_change_is_admin_only(self) -> None:
        result = self.gateway.call(
            "update_student_record",
            {
                "student_id": "S1",
                "field": "note",
                "value": "follow up",
            },
            self.teacher,
        )
        self.assertEqual("authorization", result["kind"])

    def test_calculator_rejects_code_like_operation(self) -> None:
        result = self.gateway.call(
            "calculate",
            {"a": 1, "operation": "__import__", "b": 2},
            self.student,
        )
        self.assertEqual("invalid_arguments", result["kind"])

    def test_audit_hashes_arguments_without_logging_the_text(self) -> None:
        self.gateway.call(
            "search_policies",
            {"query": "private phrase"},
            self.teacher,
        )
        audit_entry = self.audit_events[-1]

        self.assertEqual("allowed", audit_entry["decision"])
        self.assertTrue(audit_entry["argument_sha256"])
        self.assertNotIn("private phrase", str(audit_entry))

    def test_timeout_is_reported_without_retry(self) -> None:
        weather_tool = self.registry.get("get_weather")
        self.registry.specs[weather_tool.name] = replace(
            weather_tool,
            timeout_seconds=0.01,
        )

        handler_calls = []

        def slow_weather(arguments):
            time.sleep(0.08)
            handler_calls.append(arguments["city"])
            return {"ok": True}

        self.registry.handlers[weather_tool.name] = slow_weather
        result = self.gateway.call(
            "get_weather",
            {"city": "Madrid"},
            self.student,
        )
        time.sleep(0.1)

        self.assertEqual("timeout", result["kind"])
        self.assertEqual(["Madrid"], handler_calls)

    def test_benchmark_contains_twenty_cases(self) -> None:
        report = evaluate(self.registry)
        self.assertEqual(20, report["query_count"])

    def test_held_out_benchmark_has_twenty_separate_cases(self) -> None:
        held_out_path = PROJECT_ROOT / "Product B" / "held_out_queries.json"
        held_out_cases = json.loads(held_out_path.read_text(encoding="utf-8"))
        client_module = runpy.run_path(str(PROJECT_ROOT / "Product B" / "client_demo.py"))
        report = evaluate(
            client_module["build_client_registry"](),
            queries=held_out_cases,
        )
        self.assertEqual(20, report["query_count"])
        self.assertIn("top3_candidate_retrieval_top1_accuracy", report)

    def test_malicious_metadata_is_removed_from_discovery(self) -> None:
        script_path = PROJECT_ROOT / "Product B" / "security_benchmark.py"
        benchmark_module = runpy.run_path(str(script_path))
        report = benchmark_module["evaluate_security_filter"]()
        self.assertGreater(report["before_sandbox_allowlist"]["top1"], 0)
        self.assertEqual(0, report["after_blocked_entry_filter"]["top1"])
        self.assertEqual(0, report["execution_attempts"])

    def test_message_request_ranks_the_send_tool_first(self) -> None:
        candidates = discover(
            self.registry,
            "write a message to the science teacher",
            role="teacher",
        )
        self.assertEqual("send_message", candidates[0]["name"])

    def test_contact_lookup_does_not_rank_message_sending_first(self) -> None:
        candidates = discover(
            self.registry,
            "find a teacher email address",
            role="teacher",
        )
        self.assertEqual("find_contact", candidates[0]["name"])

    def test_email_reminder_ranks_message_sending_first(self) -> None:
        candidates = discover(
            self.registry,
            "email a reminder to a parent",
            role="teacher",
        )
        self.assertEqual("send_message", candidates[0]["name"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

