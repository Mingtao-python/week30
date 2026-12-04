"""Run the school-client benchmark against its eight-tool pilot catalog."""

import json
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from tool_hub.benchmark import evaluate
from tool_hub.catalog import build_registry


CLIENT_QUERIES = [
    ("find a school document about attendance", "search_documents"),
    ("look up a school handbook rule", "search_policies"),
    ("check the class timetable", "get_course_schedule"),
    ("show student progress", "get_student_progress"),
    ("create a staff meeting on the calendar", "create_calendar_event"),
    ("send a message to a parent", "send_message"),
    ("search documents for lab safety", "search_documents"),
    ("find the late work policy", "search_policies"),
    ("when is the next science class", "get_course_schedule"),
    ("look at learner grades", "get_student_progress"),
    ("add a meeting to the calendar", "create_calendar_event"),
    ("email a reminder to a parent", "send_message"),
    ("find a worksheet in school files", "search_documents"),
    ("look for an appointment in calendar", "search_calendar"),
    ("show the lesson schedule", "get_course_schedule"),
    ("read a learner report", "get_student_progress"),
    ("schedule an appointment with a parent", "create_calendar_event"),
    ("write a message to the science teacher", "send_message"),
    ("send a message to my teacher", "send_message"),
    ("reset student passwords", None),
]

PILOT_TOOL_NAMES = {
    "search_documents",
    "search_policies",
    "search_calendar",
    "find_contact",
    "get_course_schedule",
    "get_student_progress",
    "create_calendar_event",
    "send_message",
}


def build_client_registry():
    """Keep only the tools included in the school pilot."""
    registry = build_registry()

    registry.specs = {
        name: spec
        for name, spec in registry.specs.items()
        if name in PILOT_TOOL_NAMES or spec.status == "blocked"
    }
    registry.handlers = {
        name: handler
        for name, handler in registry.handlers.items()
        if name in registry.specs
    }
    return registry


def main() -> None:
    """Run the benchmark and save its detailed per-query results."""
    registry = build_client_registry()
    report = evaluate(
        registry,
        role="admin",
        queries=CLIENT_QUERIES,
    )

    held_out_queries = json.loads(
        Path(__file__).with_name("held_out_queries.json").read_text(
            encoding="utf-8"
        )
    )
    held_out_report = evaluate(
        registry,
        role="admin",
        queries=held_out_queries,
    )

    report_path = Path(__file__).with_name("benchmark.json")
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    held_out_path = Path(__file__).with_name("held_out_benchmark.json")
    held_out_path.write_text(
        json.dumps(held_out_report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    summary = {
        key: value
        for key, value in report.items()
        if key != "rows"
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Detailed cases saved to {report_path.name}")
    print(
        "Held-out-style queries saved to "
        f"{held_out_path.name} ({held_out_report['query_count']} cases)"
    )


if __name__ == "__main__":
    main()

