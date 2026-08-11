"""Verify package-level coverage gates from coverage.json.

The legacy cleaners + math gate remains strict.  The new structural packages
are checked separately so a GUI-only gap cannot hide behind a broad total.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
DEFAULT_REPORT = ROOT / "coverage.json"

GATES: tuple[tuple[str, tuple[str, ...], float], ...] = (
    ("cleaners-math", ("src/cleantext_studio/cleaners", "src/cleantext_studio/math"), 90.0),
    ("document", ("src/cleantext_studio/document",), 85.0),
    ("core-structure", ("src/cleantext_studio/document/adapters", "src/cleantext_studio/document/tables"), 85.0),
    ("exporters", ("src/cleantext_studio/exporters",), 70.0),
    ("importers", ("src/cleantext_studio/importers",), 85.0),
    ("i18n", ("src/cleantext_studio/i18n",), 75.0),
    ("total", tuple(), 85.0),
)


def _coverage(report: dict[str, object], prefixes: tuple[str, ...]) -> float:
    files = report.get("files")
    if not isinstance(files, dict):
        raise RuntimeError("coverage.json is missing the files map")
    statements = 0
    covered = 0
    normalized = [prefix.replace("\\", "/") for prefix in prefixes]
    for path, value in files.items():
        normalized_path = path.replace("\\", "/")
        if normalized and not any(
            normalized_path.startswith(prefix) for prefix in normalized
        ):
            continue
        summary = value.get("summary")
        if not isinstance(summary, dict):
            continue
        statements += int(summary.get("num_statements", 0))
        covered += int(summary.get("covered_lines", 0))
    return (covered / statements * 100.0) if statements else 0.0


def main(path: str | None = None) -> int:
    report_path = Path(path) if path else DEFAULT_REPORT
    report = json.loads(report_path.read_text(encoding="utf-8"))
    failures: list[str] = []
    for name, prefixes, threshold in GATES:
        value = _coverage(report, prefixes)
        marker = "OK" if value >= threshold else "FAIL"
        print(f"{marker} {name}: {value:.2f}% (threshold {threshold:.0f}%)")
        if value < threshold:
            failures.append(name)
    if failures:
        print(f"coverage gates failed: {', '.join(failures)}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else None))
