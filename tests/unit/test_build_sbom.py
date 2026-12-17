from __future__ import annotations

from importlib.metadata import distribution

from cyclonedx.model.component import Component

from cleantext_studio.version import __version__
from scripts.build_sbom import package_license


def test_sbom_package_license_records_expression_and_version() -> None:
    package = distribution("pyside6")
    component = Component(name="PySide6", version=package.version)

    license_expression = package_license(component)

    assert license_expression.value == "LGPL-3.0-only"
    assert __version__ == "3.1.0-rc.1"


def test_sbom_rejects_dependency_version_drift() -> None:
    component = Component(name="PySide6", version="0.0")

    try:
        package_license(component)
    except RuntimeError as error:
        assert "does not match the SBOM version" in str(error)
    else:
        raise AssertionError("A version mismatch must fail SBOM generation")
