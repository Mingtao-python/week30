"""Run the full-catalog benchmark and save its results."""

import json
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from tool_hub.benchmark import evaluate
from tool_hub.catalog import build_registry


def main() -> None:
    """Measure discovery with the complete approved tool list."""
    report = evaluate(build_registry())

    report_path = Path(__file__).with_name("benchmark.json")
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    summary = {
        key: value
        for key, value in report.items()
        if key != "rows"
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

