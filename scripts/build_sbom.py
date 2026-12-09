"""Build the release SBOM with a complete root dependency graph."""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import logging
import re
import sys
import tomllib
from pathlib import Path

from cyclonedx.model import Property
from cyclonedx.model.component import Component, ComponentType
from cyclonedx.model.license import DisjunctiveLicense, LicenseExpression
from cyclonedx.output import make_outputter
from cyclonedx.schema import OutputFormat, SchemaVersion
from cyclonedx.validation import make_schemabased_validator
from cyclonedx_py._internal import PropertyName, PropertyValue
from cyclonedx_py._internal.requirements import RequirementsBB
from packaging.requirements import Requirement

from cleantext_studio import __version__


def normalize_name(name: str) -> str:
    """Normalize a Python package name for lock-to-component lookup."""
    return re.sub(r"[-_.]+", "-", name).lower()


def package_license(component: Component) -> LicenseExpression | DisjunctiveLicense:
    try:
        package = importlib.metadata.distribution(component.name)
    except importlib.metadata.PackageNotFoundError as error:
        raise RuntimeError(
            f"Locked component {component.name} is not installed in the build environment"
        ) from error
    if package.version != component.version:
        raise RuntimeError(
            f"Installed {component.name} {package.version} does not match the SBOM version {component.version}"
        )

    if normalize_name(component.name) in {
        "pyside6",
        "pyside6-addons",
        "pyside6-essentials",
        "shiboken6",
    }:
        return LicenseExpression(value="LGPL-3.0-only")

    declared = package.metadata.get("License-Expression") or package.metadata.get("License")
    if declared and declared.strip().upper() not in {"UNKNOWN", "NONE"}:
        value = declared.strip()
        if re.fullmatch(r"[A-Za-z0-9.+()\-\s]+", value):
            return LicenseExpression(value=value)
        return DisjunctiveLicense(name=value)

    classifiers = package.metadata.get_all("Classifier") or []
    license_classifier = next(
        (item.partition(" :: ")[2] for item in classifiers if item.startswith("License :: ")),
        None,
    )
    return DisjunctiveLicense(name=license_classifier or "NOASSERTION")


def runtime_graph(
    requirements_path: Path,
    pyproject_path: Path,
    available_components: dict[str, Component],
) -> tuple[set[str], set[str], dict[str, set[str]]]:
    lock_names = {
        normalize_name(line.split("==", 1)[0].split(";", 1)[0].strip())
        for line in requirements_path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#") and "==" in line
    }
    project = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))["project"]
    direct_names = {
        normalize_name(requirement.name)
        for value in project.get("dependencies", [])
        if (requirement := Requirement(value)).marker is None or requirement.marker.evaluate()
    }

    runtime_names = set(direct_names)
    edges: dict[str, set[str]] = {}
    pending = list(direct_names)
    while pending:
        parent_name = pending.pop()
        parent = available_components.get(parent_name)
        if parent is None:
            raise RuntimeError(
                f"Runtime dependency {parent_name} is not present in requirements.lock"
            )
        try:
            package = importlib.metadata.distribution(parent.name)
        except importlib.metadata.PackageNotFoundError as error:
            raise RuntimeError(f"Runtime dependency {parent.name} is not installed") from error
        if package.version != parent.version:
            raise RuntimeError(
                f"Runtime dependency {parent.name} does not match its locked version"
            )

        for raw_requirement in package.requires or []:
            requirement = Requirement(raw_requirement)
            if requirement.marker is not None and not requirement.marker.evaluate():
                continue
            child_name = normalize_name(requirement.name)
            if child_name not in lock_names:
                raise RuntimeError(
                    f"Runtime dependency {parent.name} -> {child_name} is missing from requirements.lock"
                )
            edges.setdefault(parent_name, set()).add(child_name)
            if child_name not in runtime_names:
                runtime_names.add(child_name)
                pending.append(child_name)
    return runtime_names, direct_names, edges


def build_sbom(
    requirements_path: Path,
    pyproject_path: Path,
    output_path: Path,
    *,
    target: str,
    version: str,
) -> None:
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
    root.version = version
    bom.metadata.properties.add(Property(name="cleantext:release:target", value=target))
    bom.metadata.properties.add(
        Property(name="cleantext:release:dependency-lock", value=requirements_path.name)
    )

    components_by_name = {normalize_name(component.name): component for component in bom.components}
    runtime_names, direct_names, runtime_edges = runtime_graph(
        requirements_path, pyproject_path, components_by_name
    )
    components_by_name = {
        name: component for name, component in components_by_name.items() if name in runtime_names
    }
    bom.components.clear()
    bom.components.update(components_by_name.values())
    for component in bom.components:
        component.licenses.add(package_license(component))
        component.properties.add(
            Property(
                name="cleantext:license:source",
                value=(
                    "project selects LGPL-3.0-only from upstream offer"
                    if normalize_name(component.name)
                    in {"pyside6", "pyside6-addons", "pyside6-essentials", "shiboken6"}
                    else "installed distribution metadata"
                ),
            )
        )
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
    for parent_name, child_names in runtime_edges.items():
        bom.register_dependency(
            components_by_name[parent_name],
            [components_by_name[name] for name in sorted(child_names)],
        )

    bom.metadata.properties.add(
        Property(name=PropertyName.Reproducible.value, value=PropertyValue.BooleanTrue.value)
    )
    bom.serial_number = None  # type: ignore[assignment]
    bom.metadata.timestamp = None  # type: ignore[assignment]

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
    parser.add_argument("--target", choices=("windows", "macos", "linux"), default="windows")
    parser.add_argument("--version", default=__version__)
    args = parser.parse_args()

    try:
        build_sbom(
            args.requirements,
            args.pyproject,
            args.output,
            target=args.target,
            version=args.version,
        )
    except Exception as error:
        print(f"SBOM build failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
