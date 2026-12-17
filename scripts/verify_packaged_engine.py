"""Verify the real sidecar in the distribution, including CLI text and Word parity."""

import argparse
import json
import subprocess
from pathlib import Path
from zipfile import ZipFile

from showcase_automation import SOURCE, cli, inspect_word, require, sha256


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    engine, folder = args.executable.resolve(), args.output.resolve()
    folder.mkdir(parents=True, exist_ok=False)
    source = SOURCE.read_text(encoding="utf8")
    target = folder / "desktop.docx"
    requests = [
        ("health", {}),
        ("clean", {"text": source, "options": {}}),
        ("export", {"format": "docx", "path": str(target), "text": source}),
    ]
    payload = "".join(
        json.dumps(
            {
                "protocolVersion": 1,
                "requestId": op,
                "operation": op,
                "payload": data,
            }
        )
        + "\n"
        for op, data in requests
    )
    process = subprocess.run(
        [str(engine)],
        cwd=folder,
        input=payload.encode(),
        capture_output=True,
        check=True,
        timeout=90,
    )
    responses = [json.loads(line) for line in process.stdout.splitlines()]
    results = {frame["requestId"]: frame.get("result") for frame in responses if frame.get("ok")}
    failures = {
        frame["requestId"]: frame.get("error")
        for frame in responses
        if frame.get("ok") is False
    }
    expected = {op for op, _ in requests}
    missing = sorted(expected - results.keys())
    require(set(results) == expected and not failures, f"Sidecar verification failed: {missing=}, {failures=}")
    require(results["health"]["structureAbi"] == 1, "Incorrect structure ABI")
    reference = cli(folder, "clean", str(SOURCE))
    require(results["clean"]["text"] == reference["text"], "CLI and sidecar cleaning diverged")
    require(results["export"]["statistics"]["nativeFormulas"] == 3, "Incorrect OMML count")
    with ZipFile(target) as document:
        require(b'w:instr="PAGE"' in document.read("word/footer1.xml"), "Missing Word page number")
    report = {
        "sidecar_sha256": sha256(engine),
        "input_sha256": sha256(SOURCE),
        "health": results["health"],
        "clean_matches_cli": True,
        "diagnostics": results["clean"]["diagnostics"],
        "export": inspect_word(target),
    }
    (folder / "desktop.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
