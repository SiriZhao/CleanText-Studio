"""Include the actual native library and never label the wheel platform-independent."""

import runpy
from pathlib import Path
from typing import Any

from hatchling.builders.hooks.plugin.interface import BuildHookInterface
from packaging.tags import platform_tags


class CustomBuildHook(BuildHookInterface):  # type: ignore[type-arg]
    def initialize(self, version: str, build_data: dict[str, Any]) -> None:
        binary = runpy.run_path("scripts/build_structure.py")["build"]()
        build_data["pure_python"] = False
        # Use the generic Linux platform until an audited manylinux build exists.
        platform = next(t for t in platform_tags() if not t.startswith(("manylinux", "musllinux")))
        build_data["tag"] = f"py3-none-{platform}"
        if version != "editable":
            build_data["force_include"][str(binary)] = f"cleantext_studio/_native/{binary.name}"
            notices = bytearray(b"CleanText Studio structure engine - upstream Cargo notices\n")
            collect = runpy.run_path("scripts/build_rust_inventory.py")["inventory"]
            # Include the complete locked engine graph, including build dependencies.
            collect(Path("engine").resolve(), offline=True, bundle=notices)
            output = Path("engine/target/RUST_ENGINE_LICENSES.txt")
            output.write_bytes(notices)
            build_data["force_include"][str(output.resolve())] = (
                f"cleantext_studio/_native/{output.name}"
            )
