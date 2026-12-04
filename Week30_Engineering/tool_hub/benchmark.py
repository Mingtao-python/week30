"""Run a repeatable comparison of tool-discovery approaches."""

from typing import Iterable

from .discovery import discover, get_words
from .registry import ToolRegistry, ToolSpec


BenchmarkCase = tuple[str, str | None]

QUERIES: list[BenchmarkCase] = [
    ("find the homework policy", "search_policies"),
    ("look up my class timetable", "get_course_schedule"),
    ("search for the exam date", "search_calendar"),
    ("find a teacher email address", "find_contact"),
    ("add 12 and 8", "calculate"),
    ("weather forecast for Madrid", "get_weather"),
    ("read student grades", "get_student_progress"),
    ("find study help resources", "list_support_resources"),
    ("search the school handbook", "search_policies"),
    ("find documents about safety", "search_documents"),
    ("look for an appointment in calendar", "search_calendar"),
    ("contact the science department", "find_contact"),
    ("calculate 9 times 4", "calculate"),
    ("check the lesson schedule", "get_course_schedule"),
    ("search school files about exams", "search_documents"),
    ("find the support policy", "search_policies"),
    ("show learner progress", "get_student_progress"),
    ("create a meeting", "create_calendar_event"),
    ("send a message to my teacher", "send_message"),
    ("remove a file from the mock list", "delete_file"),
]


def _plain_word_ranking(
    query: str,
    tools: list[ToolSpec],
    role: str,
) -> list[str]:
    """Rank tools with plain Jaccard overlap as the before-version baseline."""
    query_words = get_words(query)
    scores = []

    for tool in tools:
        if role not in tool.allowed_roles:
            continue

        catalog_text = " ".join(
            (tool.name.replace("_", " "), tool.description, *tool.tags)
        )
        tool_words = get_words(catalog_text)
        shared_words = query_words.intersection(tool_words)

        if not query_words or not shared_words:
            continue

        score = len(shared_words) / len(query_words.union(tool_words))
        scores.append((score, tool.name))

    scores.sort(key=lambda item: (-item[0], item[1]))
    return [tool_name for _, tool_name in scores]


def _top_choice_is_correct(
    ranking: list[str],
    expected_tool: str | None,
) -> bool:
    if ranking:
        return ranking[0] == expected_tool
    return expected_tool is None


def _expected_tool_is_in_top_three(
    ranking: list[str],
    expected_tool: str | None,
) -> bool:
    if expected_tool is None:
        return not ranking[:3]
    return expected_tool in ranking[:3]


def _accuracy(correct: int, total: int) -> float:
    return round(correct / total, 4) if total else 0.0


def evaluate(
    registry: ToolRegistry,
    role: str = "admin",
    queries: Iterable[BenchmarkCase] | None = None,
) -> dict:
    """Measure top-1 accuracy, recall@3, and catalog-text word counts."""
    cases = QUERIES if queries is None else list(queries)
    approved_tools = registry.list()
    visible_tools = [
        tool for tool in approved_tools
        if role in tool.allowed_roles
    ]
    tool_by_name = {tool.name: tool for tool in approved_tools}

    baseline_correct = 0
    full_catalog_retrieval_correct = 0
    top_three_correct = 0
    recall_at_three_correct = 0
    top_three_word_count = 0
    result_rows = []

    words_for_entire_catalog = sum(
        len(f"{tool.name} {tool.description}".split())
        for tool in visible_tools
    )

    for query, expected_tool in cases:
        baseline_ranking = _plain_word_ranking(
            query, visible_tools, role
        )
        baseline_choice = baseline_ranking[0] if baseline_ranking else None
        baseline_ok = baseline_choice == expected_tool
        baseline_correct += baseline_ok

        full_ranking = discover(
            registry, query, role=role, top_k=len(approved_tools)
        )
        full_names = [tool["name"] for tool in full_ranking]
        top_three_names = full_names[:3]

        full_catalog_ok = _top_choice_is_correct(full_names, expected_tool)
        top_three_ok = _top_choice_is_correct(top_three_names, expected_tool)
        recall_ok = _expected_tool_is_in_top_three(
            top_three_names, expected_tool
        )

        full_catalog_retrieval_correct += full_catalog_ok
        top_three_correct += top_three_ok
        recall_at_three_correct += recall_ok
        top_three_word_count += sum(
            len(
                f"{tool_by_name[name].name} "
                f"{tool_by_name[name].description}".split()
            )
            for name in top_three_names
        )

        result_rows.append({
            "query": query,
            "expected": expected_tool,
            "raw_baseline_top1": baseline_choice,
            "raw_baseline_ok": baseline_ok,
            "full_catalog_top1": full_names[0] if full_names else None,
            "top3_candidates": top_three_names,
            "full_catalog_top1_ok": full_catalog_ok,
            "top3_candidate_top1_ok": top_three_ok,
            "recall3_ok": recall_ok,
            "failure": None if top_three_ok else (
                "missed" if not recall_ok else "ranked_below_first"
            ),
        })

    query_count = len(result_rows)
    all_tool_words = words_for_entire_catalog * query_count
    word_reduction = (
        1 - top_three_word_count / all_tool_words
        if all_tool_words
        else 0
    )

    return {
        "method": "deterministic keyword retrieval; full-catalog vs top-3 candidate list",
        "interpretation": (
            "Both conditions use the same ranker. This measures retrieval and catalog-size "
            "reduction, not direct-all-tools vs LLM selection accuracy."
        ),
        "query_count": query_count,
        "approved_tool_count": len(approved_tools),
        "raw_jaccard_top1_accuracy_before": _accuracy(
            baseline_correct, query_count
        ),
        "full_catalog_retrieval_top1_accuracy": _accuracy(
            full_catalog_retrieval_correct, query_count
        ),
        "top3_candidate_retrieval_top1_accuracy": _accuracy(
            top_three_correct, query_count
        ),
        "top3_candidate_recall": _accuracy(
            recall_at_three_correct, query_count
        ),
        "estimated_words_all_tools": all_tool_words,
        "estimated_words_top3": top_three_word_count,
        "estimated_word_reduction": round(word_reduction, 4),
        "rows": result_rows,
    }

