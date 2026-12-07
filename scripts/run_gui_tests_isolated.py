"""Run each Python GUI test module in its own pytest process."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

SUMMARY_PATTERN = re.compile(
    r"\b(?P<count>\d+)\s+(?P<kind>passed|failed|errors?|skipped|xfailed|xpassed|deselected)\b"
)


def parse_summary(output: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for match in SUMMARY_PATTERN.finditer(output):
        kind = match.group("kind")
        key = "errors" if kind.startswith("error") else kind
        counts[key] = counts.get(key, 0) + int(match.group("count"))
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="New directory for per-module logs and the JSON summary.",
    )
    args = parser.parse_args()

    repository = Path(__file__).resolve().parents[1]
    gui_tests = repository / "tests" / "gui"
    modules = sorted(gui_tests.rglob("test_*.py"))
    if not modules:
        parser.error(f"No GUI test modules found under {gui_tests}.")

    output_dir: Path | None = None
    if args.output_dir is not None:
        output_dir = args.output_dir.resolve()
        try:
            output_dir.mkdir(parents=True, exist_ok=False)
        except FileExistsError:
            parser.error(f"Output directory already exists: {output_dir}")

    results: list[dict[str, object]] = []
    totals: dict[str, int] = {}
    for index, module in enumerate(modules, start=1):
        relative_module = module.relative_to(repository).as_posix()
        command = [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-o",
            "addopts=",
            str(module),
        ]
        started = perf_counter()
        completed = subprocess.run(
            command,
            cwd=repository,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        elapsed_seconds = round(perf_counter() - started, 3)
        output = completed.stdout + completed.stderr
        counts = parse_summary(output)
        for kind, count in counts.items():
            totals[kind] = totals.get(kind, 0) + count

        result = {
            "module": relative_module,
            "exit_code": completed.returncode,
            "duration_seconds": elapsed_seconds,
            "counts": counts,
        }
        results.append(result)

        if output_dir is not None:
            log_name = relative_module.removeprefix("tests/gui/").replace("/", "__")
            log_path = output_dir / f"{log_name}.log"
            log_path.write_text(output, encoding="utf-8")
            result["log"] = log_path.name

        state = "PASS" if completed.returncode == 0 else "FAIL"
        print(
            f"[{index}/{len(modules)}] {state} {relative_module} "
            f"({counts.get('passed', 0)} passed, {elapsed_seconds:.2f}s)",
            flush=True,
        )
        if completed.returncode != 0:
            sys.stdout.write(output)

    failed_modules = sum(result["exit_code"] != 0 for result in results)
    summary = {
        "created_at": datetime.now(UTC).isoformat(),
        "python": sys.version,
        "interpreter": sys.executable,
        "status": "PASS" if failed_modules == 0 else "FAIL",
        "module_count": len(modules),
        "failed_module_count": failed_modules,
        "counts": totals,
        "modules": results,
    }

    if output_dir is not None:
        (output_dir / "summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print(
        f"GUI modules {len(modules) - failed_modules}/{len(modules)} passed, "
        f"test counts {totals}.",
        flush=True,
    )
    if output_dir is not None:
        print(f"Evidence written to {output_dir}")
    return 0 if failed_modules == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
