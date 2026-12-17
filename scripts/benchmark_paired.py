"""Compare two trusted, local, packaged JSONL engines in alternating order."""

import argparse
import hashlib
import json
import math
import platform
import statistics
import subprocess
from contextlib import ExitStack, contextmanager
from pathlib import Path
from time import perf_counter

from benchmark_product_cleaning import CASES, corpus


@contextmanager
def engine(binary: Path):
    proc = subprocess.Popen([str(binary.resolve())], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    try:
        yield proc
    finally:
        if proc.stdin:
            proc.stdin.close()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        if proc.stdout:
            proc.stdout.close()
        if proc.returncode:
            raise RuntimeError(f"{binary.name} did not exit normally ({proc.returncode})")


def request(proc, frame: bytes, key: str) -> tuple[float, dict]:
    t = perf_counter()
    proc.stdin.write(frame)
    proc.stdin.flush()
    for line in proc.stdout:
        event = json.loads(line)
        if event.get("requestId") != key:
            raise RuntimeError("Out-of-order engine response")
        if event.get("event") == "progress":
            continue
        if not event.get("ok"):
            raise RuntimeError(event.get("error"))
        return round((perf_counter() - t) * 1000, 3), event["result"]
    raise RuntimeError("Unexpected EOF")


def encode(key: str, text: str = "") -> bytes:
    frame = {
        "protocolVersion": 1,
        "requestId": key,
        "operation": "clean" if text else "health",
        "payload": {
            "text": text,
            "options": {
                "removeMarkdown": True,
                "removeEmoji": True,
                "cleanInstructionalLabels": False,
                "preserveMath": True,
            },
        }
        if text
        else {},
    }
    return json.dumps(frame, ensure_ascii=False).encode() + b"\n"


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("before", type=Path)
    cli.add_argument("after", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--pairs", type=int, default=12)
    args = cli.parse_args()
    if args.pairs < 4 or args.pairs % 2:
        cli.error("Use an even number of pairs (at least four).")
    paths = {"before": args.before, "after": args.after}
    report = {
        "platform": platform.platform(),
        "pairs": args.pairs,
        "scope": "Warm packaged sidecar, write through parsed response, AB/BA, one warmup per case",
        "engines": {},
        "cases": {},
    }
    with ExitStack() as stack:
        engines = {}
        for label, path in paths.items():
            engines[label] = stack.enter_context(engine(path))
            _, health = request(engines[label], encode("init"), "init")
            report["engines"][label] = {
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                **health,
            }
        for case in CASES:
            text = corpus(case, 102400)
            result = {
                "bytes": len(text.encode()),
                "input_sha256": hashlib.sha256(text.encode()).hexdigest(),
            }
            times = {key: [] for key in paths}
            for i in range(-1, args.pairs):
                key = f"{case}-{i}"
                frame = encode(key, text)
                for label in reversed(paths) if i % 2 else paths:
                    elapsed, response = request(engines[label], frame, key)
                    digest = hashlib.sha256(response["text"].encode()).hexdigest()
                    if result.setdefault("output_sha256", digest) != digest:
                        raise RuntimeError(f"Output differs in {case} pair {i}")
                    if i >= 0:
                        times[label].append(elapsed)
            for label, samples in times.items():
                result[label] = {
                    "ms": samples,
                    "p50_ms": round(statistics.median(samples), 3),
                    "p95_ms": sorted(samples)[math.ceil(0.95 * args.pairs) - 1],
                }
            result["faster_pairs"] = sum(
                a < b for a, b in zip(times["after"], times["before"], strict=True)
            )
            report["cases"][case] = result
            print(case, *(result[label]["p50_ms"] for label in paths), flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
