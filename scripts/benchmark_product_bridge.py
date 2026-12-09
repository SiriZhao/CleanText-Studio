"""Measure user-visible JSON bridge round trips without loading the GUI."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import statistics
import subprocess
import sys
from pathlib import Path
from time import perf_counter
from typing import Any

from benchmark_product_cleaning import corpus

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--engine", type=Path, help="Use a PyInstaller sidecar in place of Python source")
    parser.add_argument("--runs", type=int, default=5)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    command = [str(args.engine.resolve())] if args.engine else [
        sys.executable, str(ROOT / "web/src-tauri/python/bridge.py"),
    ]
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    started = perf_counter()
    evidence: dict[str, Any] = {"engine": "packaged" if args.engine else "source", "results": []}
    process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env)
    try:
        def request(operation: str, payload: dict[str, Any], request_id: str) -> tuple[dict, float, float]:
            assert process.stdin is not None and process.stdout is not None
            begin = perf_counter()
            data = json.dumps({"protocolVersion": 1, "operation": operation,
                               "requestId": request_id, "payload": payload}, ensure_ascii=False).encode() + b"\n"
            encoded = perf_counter()
            process.stdin.write(data)
            process.stdin.flush()
            while line := process.stdout.readline():
                event = json.loads(line)
                if event.get("requestId") != request_id or event.get("event") in {"progress", "delta"}:
                    continue
                if not event.get("ok"):
                    raise RuntimeError(event["error"])
                return event["result"], (perf_counter() - begin) * 1000, (encoded - begin) * 1000
            raise RuntimeError("Bridge exited without a response.")

        health, _, _ = request("health", {}, "health")
        evidence["startup_ms"] = round((perf_counter() - started) * 1000, 3)
        evidence["engine_version"] = health["engineVersion"]
        for size in (1024, 10240, 102400):
            text = corpus("mixed", size)
            times, encoding, core = [], [], []
            for index in range(args.runs):
                payload = {"text": text, "options": {"removeMarkdown": True, "removeEmoji": True,
                           "cleanInstructionalLabels": False, "preserveMath": True}}
                result, elapsed, serialize = request("clean", payload, f"clean-{size}-{index}")
                times.append(elapsed)
                encoding.append(serialize)
                if "elapsedMs" in result.get("statistics", {}):
                    core.append(result["statistics"]["elapsedMs"])
            evidence["results"].append({
                "utf8_bytes": len(text.encode()), "runs": args.runs, "first_ms": round(times[0], 3),
                "p50_ms": round(statistics.median(times), 3), "p95_ms": round(sorted(times)[math.ceil(len(times) * .95) - 1], 3),
                "encoding_p50_ms": round(statistics.median(encoding), 3),
                "core_p50_ms": round(statistics.median(core), 3) if core else None,
                "sha256": hashlib.sha256(result["text"].encode()).hexdigest(),
            })
    finally:
        if process.stdin:
            process.stdin.close()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
    args.evidence.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(args.evidence)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
