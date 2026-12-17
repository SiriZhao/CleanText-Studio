"""Reproducible table-scan and complete document measurements for any source checkout."""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import math
import platform
import statistics
import sys
import tempfile
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import psutil
from benchmark_product_cleaning import corpus
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]


def measure(fn, count):
    samples = []
    fingerprints = set()
    for _ in range(count):
        gc.collect()
        start = perf_counter()
        value = fn()
        samples.append(round((perf_counter() - start) * 1000, 3))
        fingerprints.add(hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest())
    if len(fingerprints) != 1:
        raise RuntimeError("Non-deterministic structural result")
    return {
        "ms": samples,
        "p50_ms": statistics.median(samples),
        "p95_ms": sorted(samples)[math.ceil(count * 0.95) - 1],
        "signature_sha256": fingerprints.pop(),
        "result": value,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--runs", type=int, default=11)
    cli.add_argument("--gate", action="store_true")
    args = cli.parse_args()
    if args.runs < 3 or not (args.source / "cleantext_studio").is_dir():
        cli.error("provide a source root and at least three runs")
    sys.path.insert(0, str(args.source.resolve()))
    process = psutil.Process()
    from cleantext_studio import __version__
    from cleantext_studio.cleaners import clean_text
    from cleantext_studio.converters.engine import DocumentConverter
    from cleantext_studio.document.tables import TableDetector

    report = {
        "version": __version__,
        "platform": platform.platform(),
        "python": platform.python_version(),
        "cpu": platform.processor(),
        "idle_rss_bytes": process.memory_info().rss,
        "runs": args.runs,
        "inputs": {},
        "tests": {},
    }
    inputs = report["inputs"]
    tests = report["tests"]
    for case in ("tables", "mixed"):
        data = corpus(case, 102400)
        lines = data.split("\n")
        inputs[case] = {
            "bytes": len(data.encode()),
            "sha256": hashlib.sha256(data.encode()).hexdigest(),
        }

        def regions(lines=lines):
            found = TableDetector().detect(lines)
            return {
                "tables": len(found),
                "columns": sum(r.column_count for r in found),
                "rows": sum(r.row_count for r in found),
                "ranges": hashlib.sha256(
                    str([(r.start, r.end) for r in found]).encode()
                ).hexdigest(),
            }

        tests["scan_" + case] = measure(regions, args.runs)
        if args.gate:
            expected = sum(line.startswith("| ---") for line in lines)
            assert tests["scan_" + case]["result"]["tables"] == expected > 0
            # Allows slow shared runners but catches loss of linear scaling.
            assert tests["scan_" + case]["p50_ms"] < 150

    args.output.parent.mkdir(parents=True, exist_ok=True)
    sample = ROOT / "evaluation/showcase/field-notes.md"
    text = sample.read_text("utf8")
    inputs["showcase"] = {
        "bytes": len(text.encode()),
        "sha256": hashlib.sha256(text.encode()).hexdigest(),
    }

    def clean():
        result = clean_text(text)
        return {
            "tables": result.stats.tables_detected,
            "math": result.stats.formulas_detected,
            "cells": result.structure_report.get("table_cell"),
            "text_sha256": hashlib.sha256(result.text.encode()).hexdigest(),
        }

    tests["clean_showcase"] = measure(clean, args.runs)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as temp:
        out = Path(temp) / "result.docx"

        def convert():
            DocumentConverter().convert_file(sample, out)
            with ZipFile(out) as archive:
                xml = etree.fromstring(archive.read("word/document.xml"))
            return {
                tag: len(xml.xpath(f"//{tag}", namespaces=xml.nsmap))
                for tag in ("w:tbl", "w:tc", "m:oMath", "m:f", "m:rad", "m:nary")
            }

        tests["convert_and_verify_xml"] = measure(convert, args.runs)
    if args.gate:
        assert tests["clean_showcase"]["result"]["cells"] == 9
        assert tests["convert_and_verify_xml"]["result"] == {
            "w:tbl": 1,
            "w:tc": 9,
            "m:oMath": 3,
            "m:f": 1,
            "m:rad": 1,
            "m:nary": 1,
        }
        assert tests["convert_and_verify_xml"]["p50_ms"] < 2000

    memory = process.memory_info()
    report["end_rss_bytes"] = memory.rss
    report["peak_working_set_bytes"] = getattr(memory, "peak_wset", None)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    print(__version__, {k: v["p50_ms"] for k, v in tests.items()})


if __name__ == "__main__":
    main()
