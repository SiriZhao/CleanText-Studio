"""Check installed CLI throughput and the production WebAssembly wrapper on shared inputs."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import statistics
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

from benchmark_product_cleaning import corpus
from showcase_automation import SOURCE, executable, inspect_word, require, sha256

ROOT = Path(__file__).resolve().parents[1]


def batch(folder: Path, runs: int, count: int = 8) -> dict:
    inputs = [folder / f"notes-{index}.md" for index in range(count)]
    for item in inputs:
        item.write_bytes(SOURCE.read_bytes())
    latencies = []
    for index in range(runs):
        target = folder / str(index)
        command = [executable("cts"), "batch", "-d", str(target), "--target", "docx"]
        start = perf_counter()
        job = subprocess.run(
            [*command, *map(str, inputs)], cwd=folder, capture_output=True, timeout=90, check=True
        )
        latencies.append(round((perf_counter() - start) * 1000, 3))
        frames = [json.loads(line) for line in job.stdout.splitlines()]
        require(len(frames) == count, "Incorrect number of batch outputs")
        for number, (frame, item) in enumerate(zip(frames, inputs, strict=True), 1):
            require(frame["ok"] and frame["batch"]["index"] == number, "Batch failure")
            inspect_word(target / item.with_suffix(".docx").name)
    median = statistics.median(latencies)
    return {
        "docs_per_batch": count,
        "input_sha256": sha256(SOURCE),
        "cold_process_ms": latencies,
        "median_ms": median,
        "docs_per_second_at_median": round(count * 1000 / median, 2),
        "verified_files": count * runs,
    }


def browser(runs: int) -> dict:
    cases = {case: corpus(case, 102400) for case in ("tables", "mixed")}
    job = subprocess.run(
        ["node", "scripts/benchmark-structure.mjs"],
        input=json.dumps({"runs": runs, "cases": cases}).encode(),
        cwd=ROOT / "web",
        stdout=subprocess.PIPE,
        timeout=120,
        check=True,
    )
    report = json.loads(job.stdout)
    for case, text in cases.items():
        # Independent oracle. Each block in these two corpora has a divider.
        expected = []
        for i, line in enumerate(text.splitlines()):
            if line.startswith("| ---"):
                expected.append([i - 1, i + (4 if case == "tables" else 3)])
        result = report["tests"][case]
        require(result.pop("ranges") == expected and bool(expected), "Incorrect WASM regions")
        result["verified_ranges"] = len(expected)
        result["input_sha256"] = hashlib.sha256(text.encode()).hexdigest()
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent.resolve()) as tmp:
        report = {
            "platform": platform.platform(),
            "python": platform.python_version(),
            "batch": batch(Path(tmp), runs=5),
            "wasm": browser(runs=15),
        }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    print(args.output)


if __name__ == "__main__":
    main()
