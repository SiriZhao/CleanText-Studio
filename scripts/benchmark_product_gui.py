"""Measure stable Qt cleaning with the same input used by the native benchmark."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import statistics
import sys
from pathlib import Path
from time import perf_counter, process_time, sleep

import psutil
from benchmark_product_cleaning import corpus


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stable_source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--sizes", type=int, nargs="+", default=[1024, 10_240, 102_400])
    args = parser.parse_args()
    source = args.stable_source.resolve()
    if not (source / "cleantext_studio" / "app.py").is_file() or args.runs < 2:
        parser.error("Provide the stable src directory and at least two runs.")

    args.output.mkdir(parents=True, exist_ok=True)
    inputs = args.output / "inputs"
    inputs.mkdir(exist_ok=True)
    settings_path = str((args.output / "qt-settings").resolve())
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    sys.path.insert(0, str(source))

    began = perf_counter()
    from PySide6.QtCore import QSettings

    from cleantext_studio.app import create_app
    from cleantext_studio.models import CleanOptions

    ini_format = QSettings.Format.IniFormat
    QSettings.setDefaultFormat(ini_format)
    QSettings.setPath(ini_format, QSettings.Scope.UserScope, settings_path)
    QSettings.setPath(ini_format, QSettings.Scope.SystemScope, settings_path)
    settings = QSettings("CleanText Studio", "CleanText Studio")
    settings.setValue("updates/automatic", False)
    settings.setValue("language", "en_US")
    settings.sync()
    app, window = create_app()
    window.resize(1280, 800)
    window.show()
    app.processEvents()
    startup_ms = round((perf_counter() - began) * 1000, 3)
    window.remove_markdown.setChecked(True)
    window.remove_emoji.setChecked(True)
    window.clean_instructional.setChecked(False)
    window.protect_math.setChecked(True)

    requested = CleanOptions()
    actual = window._options()  # The normal UI options are part of the benchmark.
    differences = {
        key: [value, actual.model_dump(mode="json")[key]]
        for key, value in requested.model_dump(mode="json").items()
        if value != actual.model_dump(mode="json")[key]
    }
    process = psutil.Process()
    results = []
    for size in (1024, 10_240, 102_400, 1_048_576):
        (inputs / f"{size}.txt").write_bytes(corpus("mixed", size).encode())
    for size in args.sizes:
        text = corpus("mixed", size)
        metrics = []
        for _ in range(args.runs):
            start = perf_counter()
            cpu_start = process_time()
            window.input.setPlainText(text)
            app.processEvents()
            filled = perf_counter()
            window.clean_button.click()
            deadline = filled + 150
            while window.session.processing_state == "processing":
                app.processEvents()
                if perf_counter() > deadline:
                    raise TimeoutError(f"Qt did not finish cleaning {size} bytes.")
                sleep(0.001)
            app.processEvents()
            result = window.output.toPlainText()
            if not result:
                raise RuntimeError("Qt returned an empty result.")
            metrics.append({
                "input_ms": round((filled - start) * 1000, 3),
                "clean_and_render_ms": round((perf_counter() - filled) * 1000, 3),
                "cpu_ms": round((process_time() - cpu_start) * 1000, 3),
                "rss_bytes": process.memory_info().rss,
                "sha256": hashlib.sha256(window.session.local_result_text.encode()).hexdigest(),
            })
        latency = sorted(item["clean_and_render_ms"] for item in metrics)
        results.append({
            "size": size, "input_bytes": len(text.encode()), "runs": metrics,
            "p50_ms": statistics.median(latency),
            "p95_ms": latency[math.ceil(len(latency) * .95) - 1],
        })
        print(f"Qt {size}: {statistics.median(latency):.3f} ms", flush=True)
    window.settings_store.sync()
    (args.output / "stable-qt-application.json").write_text(json.dumps({
        "runtime": "stable Qt offscreen", "startup_ms": startup_ms,
        "options_different_from_core_default": differences, "results": results,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Measured {len(results)} stable Qt application sizes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
