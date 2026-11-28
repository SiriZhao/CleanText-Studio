"""Stage legal notices for the installed desktop runtime dependency graph."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import logging
import shutil
import sys
from pathlib import Path

from build_sbom import normalize_name, runtime_graph
from cyclonedx.model.component import Component, ComponentType
from cyclonedx_py._internal.requirements import RequirementsBB

ROOT = Path(__file__).resolve().parents[1]

PYTHON_LICENSE = Path(sys.base_prefix) / "LICENSE.txt"
CPYTHON_312_LICENSE = ROOT / "assets" / "licenses" / "CPython-3.12-LICENSE.txt"
QT_PYSIDE_NAMES = {"pyside6", "pyside6-addons", "pyside6-essentials", "shiboken6"}
PYSIDE_LGPL_SHA256 = (
    "da7eabb7bafdf7d3ae5e9f223aa5bdc1eece45ac569dc21b3b037520b4464768"
)
VENDORED_LICENSES = {
    ("webencodings", "0.5.1"): ROOT
    / "assets"
    / "licenses"
    / "webencodings-0.5.1-BSD-3-Clause.txt"
}


def component_map(components: list[Component]) -> dict[str, Component]:
    return {normalize_name(component.name): component for component in components}


def bundled_license_files(component: Component) -> list[tuple[Path, str]]:
    package = importlib.metadata.distribution(component.name)
    candidates = []
    for entry in package.files or []:
        name = Path(str(entry)).name
        normalized = name.casefold()
        if normalized == "licenseref-qt-commercial.txt":
            continue
        if normalized.startswith(("license", "licence", "copying", "notice")):
            source = Path(str(package.locate_file(entry)))
            if source.is_file():
                candidates.append((source, name))
    return candidates


def prepare_runtime_licenses(output: Path) -> None:
    bom = RequirementsBB(
        logger=logging.getLogger("cleantext-runtime-licenses"),
        index_url="https://pypi.org/simple",
        extra_index_urls=(),
    )(
        requirements_file=str(ROOT / "requirements.lock"),
        pyproject_file=str(ROOT / "pyproject.toml"),
        mc_type=ComponentType.APPLICATION,
    )
    available = component_map(list(bom.components))
    runtime_names, direct_names, _ = runtime_graph(
        ROOT / "requirements.lock", ROOT / "pyproject.toml", available
    )

    output.mkdir(parents=True, exist_ok=True)
    license_directory = output / "licenses"
    license_directory.mkdir(exist_ok=True)
    inventory = []
    notices = []
    missing = []

    for normalized_name in sorted(runtime_names):
        component = available[normalized_name]
        package = importlib.metadata.distribution(component.name)
        declared = package.metadata.get("License-Expression") or package.metadata.get("License")
        classifiers = package.metadata.get_all("Classifier") or []
        if not declared:
            declared = next(
                (
                    item.partition(" :: ")[2]
                    for item in classifiers
                    if item.startswith("License :: ")
                ),
                "NOASSERTION",
            )
        scope = "direct" if normalized_name in direct_names else "transitive"
        inventory.append(f"| {component.name} | {component.version} | {declared} | {scope} |")

        if normalized_name in QT_PYSIDE_NAMES:
            continue
        files = bundled_license_files(component)
        vendored_license = VENDORED_LICENSES.get(
            (normalized_name, str(component.version))
        )
        if not files and vendored_license and vendored_license.is_file():
            files = [(vendored_license, vendored_license.name)]
        if not files:
            missing.append(f"{component.name} {component.version} ({declared})")
            continue

        for source, filename in files:
            safe_name = f"{normalized_name}-{component.version}-{filename}"
            shutil.copyfile(source, license_directory / safe_name)
            notice = source.read_text(encoding="utf-8", errors="replace").strip()
            notices.append(f"## {component.name} {component.version} - {filename}\n\n{notice}")

    python_license = PYTHON_LICENSE
    python_license_source = "interpreter distribution"
    if not python_license.is_file() and sys.version_info[:2] == (3, 12):
        python_license = CPYTHON_312_LICENSE
        python_license_source = "official CPython v3.12.14 source"
    if not python_license.is_file():
        missing.append(f"CPython {sys.version_info.major}.{sys.version_info.minor} license text")
    else:
        shutil.copyfile(python_license, license_directory / "CPython-LICENSE.txt")
        notice = python_license.read_text(encoding="utf-8", errors="replace").strip()
        notices.append(
            f"## CPython {sys.version_info.major}.{sys.version_info.minor} "
            f"({python_license_source})\n\n{notice}"
        )

    qt_license = ROOT / "assets" / "licenses" / "LGPL-3.0-only.txt"
    qt_notice = ROOT / "assets" / "licenses" / "Qt-LGPL-3.0-NOTICE.md"
    if not qt_license.is_file() or not qt_notice.is_file():
        missing.append("Qt 6 / PySide6 LGPL-3.0-only license text and notice")
    else:
        actual_license_hash = hashlib.sha256(qt_license.read_bytes()).hexdigest()
        if actual_license_hash != PYSIDE_LGPL_SHA256:
            missing.append(
                "PySide 6.11.1 upstream LGPL-3.0-only license text "
                f"(expected SHA-256 {PYSIDE_LGPL_SHA256}, got {actual_license_hash})"
            )
        shutil.copyfile(qt_license, license_directory / "LGPL-3.0-only.txt")
        shutil.copyfile(qt_notice, output / "QT_LGPL_NOTICE.md")
        notice = qt_notice.read_text(encoding="utf-8").strip()
        notices.append(f"## Qt 6 and PySide6 LGPL-3.0-only\n\n{notice}")
        if not all(
            item in notice
            for item in (
                "qt-everywhere-src-6.11.1.tar.xz",
                "252acef8c5ae68074d91cadba2ee4a83465051bbb970dd26e8f0daa0f3904e03",
                "pyside-setup/archive/73fb12a067c2e8f7a464a310aaee2860fa2b64d2.tar.gz",
            )
        ):
            missing.append(
                "Verified Qt 6.11.1 and PySide 6.11.1 corresponding-source references"
            )

    (output / "THIRD_PARTY_LICENSES.md").write_text(
        "\n".join(
            [
                "# Desktop runtime dependency licenses",
                "",
                "Versions and license expressions are read from the locked build environment.",
                "",
                "| Component | Version | Declared license | Dependency scope |",
                "| --- | --- | --- | --- |",
                *inventory,
                "",
                "Full supplied license texts are under licenses/. Qt LGPL distribution details are in QT_LGPL_NOTICE.md.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (output / "THIRD_PARTY_NOTICES.md").write_text(
        "# Desktop third-party notices\n\n" + "\n\n".join(notices) + "\n",
        encoding="utf-8",
    )

    if missing:
        raise RuntimeError("Required runtime license texts are missing:\n- " + "\n- ".join(missing))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        prepare_runtime_licenses(args.output)
    except Exception as error:
        print(f"Runtime license staging failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
