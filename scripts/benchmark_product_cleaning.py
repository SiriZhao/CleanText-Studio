"""Compare deterministic cleaning on the same corpus and Python environment."""

from __future__ import annotations

import argparse
import cProfile
import gc
import hashlib
import json
import math
import os
import platform
import pstats
import statistics
import sys
from pathlib import Path
from time import perf_counter, process_time

CASES = {
    "office": "Quarterly review\n\nPlease retain the approval steps. The owner confirms the schedule.\nThe next review is on Monday.\n\n1. Update the register.\n2. Archive the signed copy.\n\n",
    "mixed": "# 实验 Notes\n\nThis is a **repeatable** example。温度为 23 °C, 使用样本 β 和 café 🙂。\n\n| Group | Value |\n| --- | --- |\n| A | 12 kg |\n| B | 13 kg |\n\n> Keep $x_i$ and the original precision.\n\n$$\n\\bar{x} = \\frac{1}{n}\\sum_{i=1}^{n}x_i\n$$\n\n" + "\x60\x60\x60python\nrecord = {'α': 1}\n\x60\x60\x60\n\n",
    "tables": "## Catalog\n\n| Item | Symbol | Comment |\n| --- | --- | --- |\n| Sample A | $x_i$ | one |\n| Sample B | $y_i$ | two |\n| Sample C | $z_i$ | three |\n\n",
    "equations": "# Calculations\n\nThe balance condition is $G(t) = m \\cdot a$.\n\n$$\n\\sum_{i=1}^{n}{x_i^2}=\\frac{Q}{n}\n$$\n\n",
    "long_line": "Latency 23 ms in batch α, reported at 13:00. ",
    "line_breaks": "the next line continues this unfinished paragraph\n",
}


def corpus(case: str, size: int) -> str:
    pattern = CASES[case]
    return pattern * max(1, size // len(pattern.encode("utf-8")))


def main() -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path, help="Directory containing the source cleantext_studio package")
    cli.add_argument("output", type=Path)
    cli.add_argument("--sizes", nargs="+", type=int, default=[1024, 10240, 102400])
    cli.add_argument("--cases", nargs="+", choices=sorted(CASES), default=list(CASES))
    cli.add_argument("--runs", type=int, default=5)
    cli.add_argument("--profile", type=Path)
    args = cli.parse_args()
    if not (args.source / "cleantext_studio").is_dir() or args.runs < 1:
        cli.error("source must contain cleantext_studio and runs must be positive")
    sys.path.insert(0, str(args.source.resolve()))

    started = perf_counter()
    import psutil

    from cleantext_studio.cleaners import clean_text
    from cleantext_studio.models import CleanOptions

    import_ms = (perf_counter() - started) * 1000
    process = psutil.Process()
    results = []
    options = CleanOptions()
    for case in args.cases:
        for size in args.sizes:
            text = corpus(case, size)
            elapsed = []
            cpu = []
            rss = []
            for _ in range(args.runs):
                gc.collect()
                wall_start, cpu_start = perf_counter(), process_time()
                result = clean_text(text, options)
                elapsed.append((perf_counter() - wall_start) * 1000)
                cpu.append((process_time() - cpu_start) * 1000)
                rss.append(process.memory_info().rss)
                fingerprint = hashlib.sha256(result.text.encode()).hexdigest()
                del result
            sorted_elapsed = sorted(elapsed)
            results.append({
                "corpus": case, "bytes": len(text.encode()), "runs": len(elapsed),
                "first_ms": round(elapsed[0], 3), "p50_ms": round(statistics.median(elapsed), 3),
                "p95_ms": round(sorted_elapsed[math.ceil(len(elapsed) * 0.95) - 1], 3),
                "cpu_p50_ms": round(statistics.median(cpu), 3),
                "sampled_rss_bytes": max(rss), "output_sha256": fingerprint,
            })
    if args.profile:
        profiler = cProfile.Profile()
        profiler.runcall(clean_text, corpus("mixed", 102400), options)
        with args.profile.open("w", encoding="utf-8") as stream:
            pstats.Stats(profiler, stream=stream).strip_dirs().sort_stats("cumulative").print_stats(32)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({
        "platform": platform.platform(), "processor": platform.processor(), "logical_cpus": os.cpu_count(),
        "memory_bytes": psutil.virtual_memory().total, "python": platform.python_version(),
        "source": args.source.as_posix(), "import_ms": round(import_ms, 3), "results": results,
    }, indent=2) + "\n", encoding="utf-8")
    print(f"{len(results)} data points in {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
