"""Rank likely tools without showing the whole catalog to a model."""

import re
from typing import Any

from .registry import ToolRegistry


QUERY_SYNONYMS = {
    "timetable": {"schedule", "course"},
    "classes": {"course", "schedule"},
    "learner": {"student"},
    "pupil": {"student"},
    "rules": {"policy"},
    "handbook": {"policy"},
    "mail": {"message", "send"},
    "email": {"message", "send"},
    "meeting": {"calendar", "event"},
    "appointment": {"calendar", "event"},
    "forecast": {"weather"},
    "file": {"document"},
    "find": {"search"},
    "marks": {"progress", "student"},
    "grades": {"progress", "student"},
    "edit": {"update"},
    "remove": {"delete"},
    "look": {"search"},
    "add": {"calculate", "math"},
    "write": {"send", "message"},
}
COMMON_WORDS = {
    "a", "an", "and", "about", "for", "i", "in", "it", "me",
    "my", "of", "the", "to", "with",
}
WRITE_WORDS = {"create", "send", "update", "delete", "add", "remove"}
WRITE_CONTEXT_WORDS = {"reminder", "message", "reply", "send", "write"}
READ_INTENT_WORDS = {
    "address", "contact", "find", "get", "lookup", "read", "search", "show", "where",
}
SCHEDULED_ITEMS = {"appointment", "meeting", "event"}
PASSWORD_CHANGE_WORDS = {"reset", "change", "update", "set"}


def get_words(text: str, expand_synonyms: bool = False) -> set[str]:
    """Split text into words and optionally add query synonyms."""
    words = set(re.findall(r"[a-z0-9]+", text.lower()))
    words -= COMMON_WORDS

    if not expand_synonyms:
        return words

    expanded_words = set(words)
    for word in words:
        synonyms = QUERY_SYNONYMS.get(word)
        if synonyms:
            expanded_words.update(synonyms)
    return expanded_words


def score_tool(
    query: str,
    name: str,
    description: str,
    tags: tuple[str, ...] = (),
) -> float:
    """Score a tool by the Jaccard overlap between query and catalog words."""
    query_words = get_words(query, expand_synonyms=True)
    catalog_text = " ".join((name.replace("_", " "), description, *tags))
    tool_words = get_words(catalog_text)

    shared_words = query_words.intersection(tool_words)
    if not query_words or not shared_words:
        return 0.0

    all_words = query_words.union(tool_words)
    return len(shared_words) / len(all_words)


def _is_unsupported_password_change(query_words: set[str]) -> bool:
    asks_to_change_password = bool(query_words.intersection(PASSWORD_CHANGE_WORDS))
    mentions_password = any(word.startswith("password") for word in query_words)
    return asks_to_change_password and mentions_password


def _is_explicit_write_request(query_words: set[str]) -> bool:
    if query_words.intersection(WRITE_WORDS):
        return True

    if "email" in query_words and query_words.intersection(WRITE_CONTEXT_WORDS):
        return True

    asks_to_schedule_something = (
        "schedule" in query_words
        and bool(query_words.intersection(SCHEDULED_ITEMS))
    )
    return asks_to_schedule_something


def discover(
    registry: ToolRegistry,
    query: str,
    role: str = "student",
    top_k: int = 3,
) -> list[dict[str, Any]]:
    """Return approved, role-visible tools that best match a request."""
    if not isinstance(query, str) or not query.strip() or top_k < 1:
        return []

    query_words = set(re.findall(r"[a-z0-9]+", query.lower()))
    if _is_unsupported_password_change(query_words):
        return []

    explicit_write_request = _is_explicit_write_request(query_words)
    read_intent = bool(query_words.intersection(READ_INTENT_WORDS))
    ranked_tools = []

    for spec in registry.list():
        if role not in spec.allowed_roles:
            continue

        relevance = score_tool(
            query, spec.name, spec.description, spec.tags
        )

        # Similar read and write tools can share words. For a lookup request,
        # keep the high-risk write option lower unless the user asks to write.
        if spec.risk == "high" and not explicit_write_request:
            relevance *= 0.2 if read_intent else 0.8

        if relevance:
            ranked_tools.append({
                "name": spec.name,
                "score": round(relevance, 4),
                "version": spec.version,
                "risk": spec.risk,
                "description": spec.description,
                "input_schema": spec.input_schema,
                "output_schema": spec.output_schema,
            })

    return sorted(
        ranked_tools,
        key=lambda tool: (-tool["score"], tool["name"]),
    )[:top_k]

