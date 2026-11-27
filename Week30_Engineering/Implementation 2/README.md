# Implementation 2 — Discovery

tool_hub/discovery.py uses a small keyword/Jaccard baseline and a short synonym list. It returns no result for unrelated queries instead of pretending every request has a match. tool_hub/benchmark.py contains 20 fixed queries and reports top-1 accuracy, recall@3 and estimated description-word cost.

These are deterministic retrieval results, not measurements of an LLM.

