from __future__ import annotations

import os
import platform
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True, frozen=True)
class GPUInfo:
    name: str
    vendor: str
    total_memory_bytes: int | None = None
    available_memory_bytes: int | None = None


@dataclass(slots=True, frozen=True)
class HardwareSnapshot:
    cpu_name: str
    architecture: str
    physical_cores: int
    logical_cores: int
    total_memory_bytes: int | None
    available_memory_bytes: int | None
    gpus: tuple[GPUInfo, ...]
    installed_backends: tuple[str, ...]


def detect_hardware(runtime_directories: tuple[Path, ...] = ()) -> HardwareSnapshot:
    logical_cores = os.cpu_count() or 1
    cpu_name = platform.processor() or platform.machine() or "Unknown CPU"
    physical_cores = logical_cores
    total_memory: int | None = None
    available_memory: int | None = None
    if sys.platform == "win32":
        total_memory, available_memory = _windows_memory()
        cpu_name, physical_cores, logical_cores = _windows_cpu(
            cpu_name, physical_cores, logical_cores
        )
    elif sys.platform == "darwin":
        total_memory = _sysctl_bytes("hw.memsize")
        available_memory = None
        physical_cores = _sysctl_bytes("hw.physicalcpu") or physical_cores
    else:
        total_memory = _sysconf_bytes("SC_PHYS_PAGES")
        available_memory = _sysconf_bytes("SC_AVPHYS_PAGES")
        physical_cores = _linux_physical_cores() or physical_cores
    gpus = _detected_gpus()
    installed = {"cpu"}
    for directory in runtime_directories:
        if directory.is_dir():
            if any(directory.rglob("ggml-cuda*.dll")) or any(directory.rglob("libggml-cuda*.so")):
                installed.add("cuda")
            if any(directory.rglob("ggml-vulkan*.dll")) or any(directory.rglob("libggml-vulkan*.so")):
                installed.add("vulkan")
            if sys.platform == "darwin" and any(directory.rglob("llama-server")):
                installed.add("metal")
    return HardwareSnapshot(
        cpu_name=cpu_name,
        architecture=platform.machine() or "unknown",
        physical_cores=physical_cores,
        logical_cores=logical_cores,
        total_memory_bytes=total_memory,
        available_memory_bytes=available_memory,
        gpus=gpus,
        installed_backends=tuple(sorted(installed)),
    )


def recommended_model(snapshot: HardwareSnapshot) -> tuple[str, str]:
    """Return a recommendation and its reason; never prevent another model choice."""
    available = snapshot.available_memory_bytes or snapshot.total_memory_bytes
    if available is not None and available < 5 * 1024**3:
        return "qwen3.5-2b-q4km", "Lower available system memory favors Lite."
    if snapshot.gpus:
        return "qwen3.5-4b-q4km", "A supported GPU is detected; Standard is available to try."
    return "qwen3.5-2b-q4km", "Lite offers lower memory use and faster first response."


def _windows_memory() -> tuple[int | None, int | None]:
    if sys.platform != "win32":
        return None, None
    try:
        import ctypes
        from ctypes import wintypes

        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", wintypes.DWORD),
                ("dwMemoryLoad", wintypes.DWORD),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        memory = MEMORYSTATUSEX()
        memory.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)):
            return int(memory.ullTotalPhys), int(memory.ullAvailPhys)
    except (AttributeError, OSError):
        pass
    return None, None


def _detected_gpus() -> tuple[GPUInfo, ...]:
    gpus = {item.name.casefold(): item for item in _windows_gpus()}
    gpus.update({item.name.casefold(): item for item in _nvidia_gpus()})
    return tuple(gpus.values())


def _windows_gpus() -> tuple[GPUInfo, ...]:
    if sys.platform != "win32":
        return ()
    script = (
        "$items = Get-CimInstance -ClassName Win32_VideoController | "
        "Select-Object Name, AdapterRAM; "
        "@($items) | ConvertTo-Json -Compress"
    )
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
            check=True,
            capture_output=True,
            text=True,
            timeout=8,
        )
        import json

        payload = json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return ()
    if isinstance(payload, dict):
        payload = [payload]
    if not isinstance(payload, list):
        return ()
    detected: list[GPUInfo] = []
    for item in payload:
        if not isinstance(item, dict):
            continue
        name = str(item.get("Name") or "").strip()
        if not name or "virtual" in name.casefold() or "display hub" in name.casefold():
            continue
        lowered = name.casefold()
        vendor = (
            "NVIDIA" if "nvidia" in lowered
            else "Intel" if "intel" in lowered or "arc" in lowered
            else "AMD" if "amd" in lowered or "radeon" in lowered
            else "Unknown"
        )
        raw_memory = item.get("AdapterRAM")
        try:
            memory = int(raw_memory) if raw_memory else None
        except (TypeError, ValueError):
            memory = None
        detected.append(GPUInfo(name, vendor, memory, None))
    return tuple(detected)


def _nvidia_gpus() -> tuple[GPUInfo, ...]:
    executable = "nvidia-smi.exe" if sys.platform == "win32" else "nvidia-smi"
    try:
        result = subprocess.run(
            [
                executable,
                "--query-gpu=name,memory.total,memory.free",
                "--format=csv,noheader,nounits",
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=3,
        )
    except (OSError, subprocess.SubprocessError):
        return ()
    detected: list[GPUInfo] = []
    for line in result.stdout.splitlines():
        parts = [item.strip() for item in line.split(",", maxsplit=2)]
        if not parts or not parts[0]:
            continue
        total = _mib_to_bytes(parts[1]) if len(parts) > 1 else None
        free = _mib_to_bytes(parts[2]) if len(parts) > 2 else None
        detected.append(GPUInfo(parts[0], "NVIDIA", total, free))
    return tuple(detected)


def _mib_to_bytes(value: str) -> int | None:
    try:
        return int(float(value) * 1024**2)
    except ValueError:
        return None


def _sysctl_bytes(name: str) -> int | None:
    try:
        result = subprocess.run(
            ["sysctl", "-n", name], check=True, capture_output=True, text=True, timeout=3
        )
        return int(result.stdout.strip())
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def _sysconf_bytes(name: str) -> int | None:
    sysconf = getattr(os, "sysconf", None)
    if not callable(sysconf):
        return None
    try:
        page_count = sysconf(name)
        page_size = sysconf("SC_PAGE_SIZE")
        return int(page_count * page_size)
    except (OSError, ValueError):
        return None


def _windows_cpu(
    fallback_name: str, fallback_physical: int, fallback_logical: int
) -> tuple[str, int, int]:
    if sys.platform != "win32":
        return fallback_name, fallback_physical, fallback_logical
    details = (
        "$items = Get-CimInstance -ClassName Win32_Processor | "
        "Select-Object Name, NumberOfCores, NumberOfLogicalProcessors; "
        "@($items) | ConvertTo-Json -Compress"
    )
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", details],
            check=True,
            capture_output=True,
            text=True,
            timeout=8,
        )
        import json

        payload = json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return fallback_name, fallback_physical, fallback_logical
    if isinstance(payload, dict):
        payload = [payload]
    if not isinstance(payload, list) or not payload:
        return fallback_name, fallback_physical, fallback_logical
    first = payload[0]
    try:
        physical = sum(int(item["NumberOfCores"]) for item in payload)
        logical = sum(int(item["NumberOfLogicalProcessors"]) for item in payload)
    except (KeyError, TypeError, ValueError):
        physical, logical = fallback_physical, fallback_logical
    return str(first.get("Name") or fallback_name), physical, logical


def _linux_physical_cores() -> int | None:
    try:
        content = Path("/proc/cpuinfo").read_text(encoding="utf-8")
    except OSError:
        return None
    pairs: set[tuple[str, str]] = set()
    processor_id = ""
    core_id = ""
    for line in (*content.splitlines(), ""):
        if line.startswith("physical id"):
            processor_id = line.split(":", maxsplit=1)[-1].strip()
        elif line.startswith("core id"):
            core_id = line.split(":", maxsplit=1)[-1].strip()
        elif not line.strip():
            if processor_id and core_id:
                pairs.add((processor_id, core_id))
            processor_id = ""
            core_id = ""
    return len(pairs) or None
