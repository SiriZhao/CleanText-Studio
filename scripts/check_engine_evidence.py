"""Cross-check archived, synthetic CTS evidence without running Word or the product."""

import argparse
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "reports/engine"
DEMO = ROOT / "reports/showcase"
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}


def check(ok: bool, label: str) -> None:
    if not ok:
        raise SystemExit("Evidence mismatch: " + label)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf8"))


def check_showcase() -> None:
    sample = digest(ROOT / "evaluation/showcase/field-notes.md")
    auto = read(DEMO / "automation/evidence.json")
    desktop = read(DEMO / "desktop/desktop.json")
    word = read(ENGINE / "word.json")
    native = read(ENGINE / "native-non-ai-acceptance.json")
    upgrade = read(ENGINE / "diagnostic-upgrade-result.json")
    check(sample == digest(DEMO / "automation/field-notes.md"), "CLI fixture")
    check(sample == auto["sample"]["sha256"] == desktop["input_sha256"], "producer inputs")
    check(any(s["result"].get("inputSha256") == sample for s in native["stages"]), "UI input")
    check(native["status"] == auto["status"] == word["status"] == "PASS", "completion")
    check(upgrade["candidate_executable_sha256"] == native["executableSha256"], "installed app")
    check(
        upgrade["installed_runtime_removed"] and upgrade["installed_structure_library_matches"],
        "runtime lifecycle",
    )
    check(
        auto["cli_mcp"] == {"identical_inspection": True, "identical_clean_utf8": True},
        "CLI/MCP parity",
    )
    check(desktop["clean_matches_cli"] and desktop["health"]["structureAbi"] == 1, "sidecar")
    check(auto["clean"]["changes"]["table:inferred_divider"] == 1, "repair count")
    cleaned = digest(DEMO / "automation/cleaned.txt")
    check(cleaned == auto["clean"]["artifact"]["sha256"], "cleaned output")
    check(
        cleaned
        == read(ENGINE / "structure-after.json")["tests"]["clean_showcase"]["result"][
            "text_sha256"
        ],
        "benchmark output",
    )
    produced = {"automation/" + k: v["sha256"] for k, v in auto["verified_word_files"].items()}
    produced["desktop/desktop.docx"] = desktop["export"]["sha256"]
    produced["web-field-notes.docx"] = digest(DEMO / "web-field-notes.docx")
    docs = {entry["file"]: entry for entry in word["documents"]}
    check(word["closed"] and len(docs) == 5 and docs.keys() == produced.keys(), "Word fixtures")
    for name, item in docs.items():
        path = DEMO / name
        check(item["sha256After"] == item["sha256"] == produced[name] == digest(path), name)
        check(item["status"] == "PASS" and item["formulaCells"] == [1, 1], name + " in Word")
        with ZipFile(path) as doc:
            check(doc.testzip() is None, name + " CRC")
            xml = ET.fromstring(doc.read("word/document.xml"))
        tables = xml.findall(".//w:tbl", NS)
        check(len(tables) == 1 and len(xml.findall(".//m:oMath", NS)) == 3, name + " counts")
        rows = [row.findall("w:tc", NS) for row in tables[0].findall("w:tr", NS)]
        check([len(row) for row in rows] == [3, 3, 3], name + " grid")
        check(rows[1][1].find(".//m:f/m:den/m:rad", NS) is not None, name + " radical")
        check(rows[2][1].find(".//m:sSubSup", NS) is not None, name + " script")
        check(xml.find(".//m:nary", NS) is not None, name + " sum")


def check_timings() -> None:
    paired = read(ENGINE / "paired.json")
    frozen = read(DEMO / "desktop/desktop.json")
    check(paired["engines"]["after"]["sha256"] == frozen["sidecar_sha256"], "timed engine")
    large = {
        row["corpus"]: row
        for row in read(ENGINE / "clean-after.json")["results"]
        if row["bytes"] >= 100000
    }
    check(len(large) == 6 and large.keys() == paired["cases"].keys(), "paired workloads")
    for case, row in paired["cases"].items():
        check(row["output_sha256"] == large[case]["output_sha256"], case + " sidecar result")
        for key in ("before", "after"):
            check(len(row[key]["ms"]) == paired["pairs"], case + " sample count")
    for name in ("clean", "bridge", "packaged", "structure"):
        before, after = (read(ENGINE / f"{name}-{phase}.json") for phase in ("before", "after"))
        if name == "structure":
            check(before["inputs"] == after["inputs"], name + " inputs")
            wasm = read(ENGINE / "clients.json")["wasm"]["tests"]
            for case in ("tables", "mixed"):
                tag = "scan_" + case
                check(before["tests"][tag]["result"] == after["tests"][tag]["result"], tag)
                check(before["inputs"][case]["sha256"] == wasm[case]["input_sha256"], case)
                check(
                    after["tests"][tag]["result"]["tables"] == wasm[case]["verified_ranges"],
                    "WASM " + case,
                )
            continue
        fields = (
            ("corpus", "bytes", "output_sha256") if name == "clean" else ("utf8_bytes", "sha256")
        )
        check(len(before["results"]) == (12 if name == "clean" else 3), name + " cases")
        for base, rc in zip(before["results"], after["results"], strict=True):
            check(all(base[f] == rc[f] for f in (*fields, "runs")), name + " signatures")


def check_release(folder: Path) -> None:
    manifest = (ENGINE / "SHA256SUMS.txt").read_text(encoding="ascii")
    check(manifest == (folder / "SHA256SUMS.txt").read_text(encoding="ascii"), "release checksums")
    for row in manifest.splitlines():
        expected, name = row.split("  ", 1)
        check(Path(name).name == name and digest(folder / name) == expected, name)
    identity = read(folder / "BUILD-IDENTITY.json")
    automation = read(folder / "Automation-MANIFEST.json")
    check(digest(folder / automation["wheel"]) == automation["wheel_sha256"], "wheel digest")
    check(
        automation["sidecar_sha256"] == read(DEMO / "desktop/desktop.json")["sidecar_sha256"],
        "frozen engine digest",
    )
    upgrade = read(ENGINE / "diagnostic-upgrade-result.json")
    check(identity["setup_sha256"] == digest(folder / identity["setup_file"]), "Setup")
    check(
        identity["native_executable_sha256"] == upgrade["candidate_executable_sha256"],
        "diagnostic and candidate executable",
    )
    check(identity["app_id"] != upgrade["diagnostic_app_id"], "diagnostic isolation")
    with (
        ZipFile(next(folder.glob("*-Web.zip"))) as web,
        ZipFile(next(folder.glob("*.whl"))) as wheel,
    ):
        check(web.testzip() is None and wheel.testzip() is None, "archive CRC")
        rules = web.read("RUST_ENGINE_LICENSES.txt")
        check(
            rules == wheel.read("cleantext_studio/_native/RUST_ENGINE_LICENSES.txt"),
            "engine notices",
        )
        binary = wheel.read("cleantext_studio/_native/cts_structure.dll")
        check(hashlib.sha256(binary).hexdigest() == automation["wheel_native_sha256"], "wheel ABI")
        check(
            json.loads(web.read("version.json"))["buildId"]
            == json.loads(web.read("BUILD_MANIFEST.json"))["commit"],
            "Web build ID",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, help="Also verify the local Windows release folder")
    args = parser.parse_args()
    check_showcase()
    check_timings()
    if args.release:
        check_release(args.release)
    print(
        "PASS: showcase hashes, 5 Word documents, native workflow and comparable corpora"
        + (", local release" if args.release else "")
    )
