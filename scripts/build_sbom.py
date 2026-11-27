"""Build the release SBOM with a complete root dependency graph."""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from pathlib import Path

from cyclonedx.model import Property
from cyclonedx.model.component import Component, ComponentType
from cyclonedx.output import make_outputter
from cyclonedx.schema import OutputFormat, SchemaVersion
from cyclonedx.validation import make_schemabased_validator
from cyclonedx_py._internal import PropertyName, PropertyValue
from cyclonedx_py._internal.requirements import RequirementsBB


def normalize_name(name: str) -> str:
    """Normalize a Python package name for lock-to-component lookup."""
    return re.sub(r"[-_.]+", "-", name).lower()


def direct_requirement_names(lock_path: Path) -> set[str]:
    """Return normalized names declared directly by this project in the lock."""
    direct: set[str] = set()
    pending_name: str | None = None
    pending_via: list[str] = []

    def flush() -> None:
        nonlocal pending_name, pending_via
        if pending_name is not None and any(
            "cleantext-studio (pyproject.toml)" in item for item in pending_via
        ):
            direct.add(normalize_name(pending_name))
        pending_name = None
        pending_via = []

    for raw_line in lock_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.rstrip()
        if not line.strip():
            flush()
            continue
        if line.lstrip().startswith("#"):
            if pending_name is not None:
                comment = line.strip()[1:].strip()
                if comment:
                    pending_via.append(comment)
            continue
        flush()
        pending_name = line.split("==", 1)[0].split(";", 1)[0].strip()
    flush()
    return direct


def build_sbom(requirements_path: Path, pyproject_path: Path, output_path: Path) -> None:
    logger = logging.getLogger("cleantext-studio-sbom")
    bom = RequirementsBB(
        logger=logger,
        index_url="https://pypi.org/simple",
        extra_index_urls=(),
    )(
        requirements_file=str(requirements_path),
        pyproject_file=str(pyproject_path),
        mc_type=ComponentType.APPLICATION,
    )

    root = bom.metadata.component
    if root is None:
        raise RuntimeError("SBOM root component is missing")

    components_by_name = {normalize_name(component.name): component for component in bom.components}
    direct_names = direct_requirement_names(requirements_path)
    direct_components: list[Component] = []
    for name in sorted(direct_names):
        component = components_by_name.get(name)
        if component is None:
            raise RuntimeError(f"Direct dependency {name} is not present in requirements.lock")
        direct_components.append(component)

    bom.register_dependency(root, direct_components)
    root_dependency = next(
        dependency for dependency in bom.dependencies if dependency.ref == root.bom_ref
    )
    if len(root_dependency.dependencies) != len(direct_components):
        raise RuntimeError("SBOM root dependency graph is incomplete")

    bom.metadata.properties.add(
        Property(name=PropertyName.Reproducible.value, value=PropertyValue.BooleanTrue.value)
    )
    bom.serial_number = None
    bom.metadata.timestamp = None

    output = make_outputter(bom, OutputFormat.JSON, SchemaVersion.V1_6).output_as_string(indent=2)
    validation_error = make_schemabased_validator(
        OutputFormat.JSON, SchemaVersion.V1_6
    ).validate_str(output)
    if validation_error:
        raise RuntimeError(f"Generated SBOM is invalid: {validation_error.data}")

    parsed = json.loads(output)
    component_refs = {component["bom-ref"] for component in parsed["components"]}
    root_entry = next(
        dependency for dependency in parsed["dependencies"] if dependency["ref"] == "root-component"
    )
    if not root_entry.get("dependsOn"):
        raise RuntimeError("SBOM root component has no direct dependencies")
    if not set(root_entry["dependsOn"]).issubset(component_refs):
        raise RuntimeError("SBOM root dependencies reference unknown components")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(output, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requirements", type=Path, required=True)
    parser.add_argument("--pyproject", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    try:
        build_sbom(args.requirements, args.pyproject, args.output)
    except Exception as error:
        print(f"SBOM build failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
