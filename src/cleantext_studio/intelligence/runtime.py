from __future__ import annotations

import json
import os
import platform
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import cast
from urllib.parse import urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup

from .downloads import DownloadControl, DownloadProgress, download_resumable
from .model_catalog import LLAMA_CPP_RELEASE

_GITHUB_API = f"https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/{LLAMA_CPP_RELEASE}"
_PINNED_COMMIT = "2924a0e26b10f75e3f970443d5fca204cea4cae1"


class RuntimeErrorBase(RuntimeError):
    pass


class RuntimeInstallError(RuntimeErrorBase):
    pass


class RuntimeStartError(RuntimeErrorBase):
    pass


@dataclass(slots=True, frozen=True)
class RuntimeAsset:
    name: str
    url: str
    size: int
    sha256: str


@dataclass(slots=True, frozen=True)
class RuntimeInstallation:
    release: str
    backend: str
    server_path: Path
    runtime_directory: Path
    asset_names: tuple[str, ...]
    commit: str


class RuntimeInstaller:
    """Install verified official llama.cpp release assets in the app data area."""

    def __init__(
        self,
        runtime_directory: Path,
        cache_directory: Path,
        *,
        client: httpx.Client | None = None,
    ) -> None:
        self.runtime_directory = runtime_directory
        self.cache_directory = cache_directory
        self._client = client

    def install(
        self,
        backend: str,
        *,
        progress: Callable[[str, DownloadProgress], None] | None = None,
        control: DownloadControl | None = None,
        allow_download: bool = True,
    ) -> RuntimeInstallation:
        destination = self.runtime_directory / LLAMA_CPP_RELEASE / backend
        manifest = destination / "runtime.json"
        if manifest.is_file():
            current = json.loads(manifest.read_text(encoding="utf-8"))
            server_value = current.get("server_path") if isinstance(current, dict) else None
            server = Path(server_value) if isinstance(server_value, str) else Path()
            asset_values = current.get("assets", []) if isinstance(current, dict) else []
            asset_names = (
                tuple(str(item) for item in asset_values)
                if isinstance(asset_values, list)
                else ()
            )
            if (
                current.get("release") == LLAMA_CPP_RELEASE
                and current.get("commit") == _PINNED_COMMIT
                and server.is_file()
            ):
                return RuntimeInstallation(
                    LLAMA_CPP_RELEASE,
                    backend,
                    server,
                    destination,
                    asset_names,
                    _PINNED_COMMIT,
                )
        if not allow_download:
            raise RuntimeInstallError("The local inference runtime must be installed before offline use.")
        assets = self.assets_for_backend(backend)
        self.runtime_directory.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(
            prefix=f".{LLAMA_CPP_RELEASE}-{backend}-", dir=self.runtime_directory
        ) as temporary:
            staging = Path(temporary)
            for asset in assets:
                progress_callback: Callable[[DownloadProgress], None] | None = None
                if progress is not None:
                    def report_progress(item: DownloadProgress, name: str = asset.name) -> None:
                        progress(name, item)

                    progress_callback = report_progress
                archive = download_resumable(
                    asset.url,
                    self.cache_directory / LLAMA_CPP_RELEASE / asset.name,
                    expected_size=asset.size,
                    expected_sha256=asset.sha256,
                    client=self._client,
                    control=control,
                    progress=progress_callback,
                )
                unpacked = staging / Path(asset.name).stem
                unpacked.mkdir(parents=True, exist_ok=True)
                _safe_extract(archive, unpacked)
            server_name = "llama-server.exe" if os.name == "nt" else "llama-server"
            servers = list(staging.rglob(server_name))
            if not servers:
                raise RuntimeInstallError(f"Runtime archive does not contain {server_name}.")
            server = servers[0]
            _verify_server(server, LLAMA_CPP_RELEASE)
            if os.name != "nt":
                server.chmod(server.stat().st_mode | 0o111)
            destination.parent.mkdir(parents=True, exist_ok=True)
            if destination.exists():
                shutil.rmtree(destination)
            shutil.copytree(staging, destination)
        installed_servers = list(destination.rglob(server_name))
        if not installed_servers:
            raise RuntimeInstallError("Installed llama.cpp runtime is incomplete.")
        installed = installed_servers[0]
        metadata = {
            "schema_version": 1,
            "release": LLAMA_CPP_RELEASE,
            "commit": _PINNED_COMMIT,
            "backend": backend,
            "assets": [asset.name for asset in assets],
            "asset_sha256": {asset.name: asset.sha256 for asset in assets},
            "server_path": str(installed),
            "license": "MIT",
        }
        (destination / "runtime.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return RuntimeInstallation(
            LLAMA_CPP_RELEASE,
            backend,
            installed,
            destination,
            tuple(asset.name for asset in assets),
            _PINNED_COMMIT,
        )

    def assets_for_backend(self, backend: str) -> tuple[RuntimeAsset, ...]:
        if backend not in {"auto", "cpu", "cuda", "vulkan", "metal"}:
            raise ValueError(f"Unsupported inference backend: {backend}")
        release = self._release_metadata(backend)
        raw_assets = release.get("assets", [])
        if not isinstance(raw_assets, list):
            raise RuntimeInstallError("llama.cpp release metadata has no asset list.")
        assets = {
            str(item["name"]): item
            for item in raw_assets
            if isinstance(item, dict) and isinstance(item.get("name"), str)
        }
        names = _asset_names(backend, sys.platform, platform.machine())
        selected: list[RuntimeAsset] = []
        for name in names:
            item = assets.get(name)
            if not item:
                raise RuntimeInstallError(f"llama.cpp release {LLAMA_CPP_RELEASE} is missing {name}.")
            digest = str(item.get("digest") or "")
            if not digest.startswith("sha256:"):
                raise RuntimeInstallError(f"llama.cpp asset {name} has no SHA256 digest.")
            selected.append(
                RuntimeAsset(
                    name=name,
                url=str(item["browser_download_url"]),
                    size=int(item["size"]),
                    sha256=digest.removeprefix("sha256:"),
                )
            )
        return tuple(selected)

    def _release_metadata(self, backend: str = "auto") -> dict[str, object]:
        client, own_client = self._client_for_request()
        try:
            try:
                response = client.get(_GITHUB_API)
                response.raise_for_status()
                raw_payload = response.json()
                if not isinstance(raw_payload, dict):
                    raise ValueError("llama.cpp API response was not an object")
                payload = cast(dict[str, object], raw_payload)
            except (httpx.HTTPError, ValueError):
                payload = self._release_metadata_from_pages(client, backend)
        finally:
            if own_client:
                client.close()
        if payload.get("tag_name") != LLAMA_CPP_RELEASE:
            raise RuntimeInstallError("llama.cpp release tag did not match the pinned version.")
        commit = str(payload.get("target_commitish", ""))
        if re.fullmatch(r"[0-9a-fA-F]{7,40}", commit) and (
            commit.lower() not in {_PINNED_COMMIT, _PINNED_COMMIT[:7]}
        ):
            raise RuntimeInstallError("llama.cpp release tag resolved to an unexpected commit.")
        return payload

    def _release_metadata_from_pages(
        self, client: httpx.Client, backend: str = "auto"
    ) -> dict[str, object]:
        """Use GitHub's public release pages when the unauthenticated API is rate limited."""
        page_url = f"https://github.com/ggml-org/llama.cpp/releases/tag/{LLAMA_CPP_RELEASE}"
        assets_url = f"https://github.com/ggml-org/llama.cpp/releases/expanded_assets/{LLAMA_CPP_RELEASE}"
        try:
            page = client.get(page_url)
            page.raise_for_status()
            expanded = client.get(assets_url)
            expanded.raise_for_status()
        except httpx.HTTPError as exc:
            raise RuntimeInstallError(
                "Could not read the pinned llama.cpp release pages."
            ) from exc

        page_text = BeautifulSoup(page.text, "html.parser").get_text(" ", strip=True)
        if LLAMA_CPP_RELEASE not in page_text or _PINNED_COMMIT[:7] not in page_text:
            raise RuntimeInstallError("llama.cpp release page did not match the pinned source commit.")

        required_names = set(_asset_names(backend, sys.platform, platform.machine()))
        assets: list[dict[str, object]] = []
        document = BeautifulSoup(expanded.text, "html.parser")
        for anchor in document.select("a[href*='/releases/download/']"):
            name = anchor.get_text(strip=True)
            href = str(anchor.get("href", ""))
            if name not in required_names or not href:
                continue
            row = anchor.find_parent("li")
            row_text = row.get_text(" ", strip=True) if row else ""
            digest_match = re.search(
                r"sha256:\s*([0-9a-fA-F]{64})", row_text, re.IGNORECASE
            )
            if not digest_match:
                continue
            download_url = urljoin("https://github.com", href)
            try:
                head = client.head(download_url)
                head.raise_for_status()
                size = int(head.headers.get("content-length", "0"))
            except (httpx.HTTPError, ValueError):
                continue
            if size <= 0 or Path(urlsplit(download_url).path).name != name:
                continue
            assets.append(
                {
                    "name": name,
                    "browser_download_url": download_url,
                    "size": size,
                    "digest": f"sha256:{digest_match.group(1).lower()}",
                }
            )
        if not assets:
            raise RuntimeInstallError(
                "The pinned llama.cpp release pages did not provide verifiable assets."
            )
        return {
            "tag_name": LLAMA_CPP_RELEASE,
            "target_commitish": _PINNED_COMMIT,
            "assets": assets,
        }

    def _client_for_request(self) -> tuple[httpx.Client, bool]:
        if self._client is not None:
            return self._client, False
        return (
            httpx.Client(
                follow_redirects=True,
                timeout=httpx.Timeout(connect=20, read=60, write=60, pool=20),
                headers={
                    "Accept": "application/vnd.github+json",
                    "User-Agent": "CleanText-Studio/3.0.0",
                },
            ),
            True,
        )


def _asset_names(backend: str, system: str, machine: str) -> tuple[str, ...]:
    is_arm = machine.lower() in {"arm64", "aarch64"}
    if system == "win32":
        arch = "arm64" if is_arm else "x64"
        chosen = backend if backend != "auto" else "cpu"
        if chosen == "cpu":
            return (f"llama-{LLAMA_CPP_RELEASE}-bin-win-cpu-{arch}.zip",)
        if chosen == "cuda":
            cuda = "13.5-arm64" if is_arm else "13.5-x64"
            if is_arm:
                return (
                    f"llama-{LLAMA_CPP_RELEASE}-bin-win-cuda-{cuda}.zip",
                    f"cudart-llama-bin-win-cuda-{cuda}.zip",
                )
            return (
                f"llama-{LLAMA_CPP_RELEASE}-bin-win-cuda-{cuda}.zip",
                f"cudart-llama-bin-win-cuda-{cuda}.zip",
            )
        if chosen == "vulkan":
            return (f"llama-{LLAMA_CPP_RELEASE}-bin-win-vulkan-{arch}.zip",)
        raise RuntimeInstallError(f"{chosen} is not available for Windows.")
    if system == "darwin":
        if backend not in {"auto", "cpu", "metal"}:
            raise RuntimeInstallError(f"{backend} is not available for macOS.")
        arch = "arm64" if is_arm else "x64"
        return (f"llama-{LLAMA_CPP_RELEASE}-bin-macos-{arch}.tar.gz",)
    if system.startswith("linux"):
        if backend in {"auto", "cpu"}:
            return (
                f"llama-{LLAMA_CPP_RELEASE}-bin-ubuntu-{'arm64' if is_arm else 'x64'}.tar.gz",
            )
        if backend == "vulkan":
            return (
                f"llama-{LLAMA_CPP_RELEASE}-bin-ubuntu-vulkan-{'arm64' if is_arm else 'x64'}.tar.gz",
            )
        if backend == "cuda" and not is_arm:
            return (
                f"llama-{LLAMA_CPP_RELEASE}-bin-ubuntu-cuda-12.8-x64.tar.gz",
                f"cudart-llama-{LLAMA_CPP_RELEASE}-bin-ubuntu-cuda-12.8-x64.tar.gz",
            )
        raise RuntimeInstallError(f"{backend} is not available for this Linux architecture.")
    raise RuntimeInstallError(f"Unsupported operating system: {system}.")


def _safe_extract(archive: Path, destination: Path) -> None:
    destination = destination.resolve()

    def target_for(name: str) -> Path:
        target = (destination / name).resolve()
        if target != destination and destination not in target.parents:
            raise RuntimeInstallError("Runtime archive contains a path traversal entry.")
        return target

    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as zip_bundle:
            total = 0
            for item in zip_bundle.infolist():
                if item.is_dir():
                    continue
                if item.external_attr >> 28 == 0xA:
                    raise RuntimeInstallError("Runtime archive contains a symbolic link.")
                total += item.file_size
                if item.file_size < 0 or total > 3 * 1024**3:
                    raise RuntimeInstallError("Runtime archive exceeds the supported expansion size.")
                target = target_for(item.filename)
                target.parent.mkdir(parents=True, exist_ok=True)
                with zip_bundle.open(item) as source, target.open("wb") as output:
                    shutil.copyfileobj(source, output, length=1024 * 1024)
        return
    if tarfile.is_tarfile(archive):
        with tarfile.open(archive, "r:*") as tar_bundle:
            total = 0
            for tar_item in tar_bundle:
                if tar_item.isdir():
                    target_for(tar_item.name).mkdir(parents=True, exist_ok=True)
                    continue
                if not tar_item.isfile():
                    raise RuntimeInstallError("Runtime archive contains a link or special file.")
                total += tar_item.size
                if tar_item.size < 0 or total > 3 * 1024**3:
                    raise RuntimeInstallError("Runtime archive exceeds the supported expansion size.")
                tar_source = tar_bundle.extractfile(tar_item)
                if tar_source is None:
                    raise RuntimeInstallError("Runtime archive contains an unreadable file.")
                target = target_for(tar_item.name)
                target.parent.mkdir(parents=True, exist_ok=True)
                with tar_source, target.open("wb") as output:
                    shutil.copyfileobj(tar_source, output, length=1024 * 1024)
        return
    raise RuntimeInstallError("Unrecognized llama.cpp runtime archive format.")


def _verify_server(server: Path, expected_version: str) -> None:
    try:
        result = subprocess.run(
            [str(server), "--version"],
            check=True,
            capture_output=True,
            text=True,
            timeout=20,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeInstallError("The downloaded llama-server executable did not start.") from exc
    version_text = result.stdout + result.stderr
    build_match = re.fullmatch(r"b(\d+)", expected_version)
    version_matches = expected_version in version_text or (
        build_match is not None
        and re.search(rf"\bbuild\s+{build_match.group(1)}\b", version_text, re.IGNORECASE)
    )
    commit_matches = _PINNED_COMMIT[:7].lower() in version_text.lower()
    if not version_matches or not commit_matches:
        raise RuntimeInstallError("llama-server reported a version different from the pinned build.")


class LlamaRuntime:
    """Own one local llama-server process; loopback only and no external server reuse."""

    def __init__(self, log_path: Path, *, idle_unload_seconds: int = 600) -> None:
        if idle_unload_seconds < 0:
            raise ValueError("idle_unload_seconds cannot be negative.")
        self.log_path = log_path
        self.idle_unload_seconds = idle_unload_seconds
        self.process: subprocess.Popen[bytes] | None = None
        self.model_path: Path | None = None
        self.endpoint: str | None = None
        self.session_api_key: str | None = None
        self.version: str | None = None
        self.backend: str | None = None
        self.loaded_at: float | None = None
        self.last_activity = time.monotonic()
        self._lock = threading.RLock()
        self._stop_monitor = threading.Event()
        self._monitor: threading.Thread | None = None

    def start(
        self,
        installation: RuntimeInstallation,
        model_path: Path,
        *,
        context_size: int = 8192,
        threads: int | None = None,
        gpu_layers: int | str = "auto",
        reasoning: str = "off",
        model_alias: str | None = None,
        readiness_timeout: float = 180,
    ) -> str:
        model = model_path.resolve(strict=True)
        if not model.is_file():
            raise RuntimeStartError("The selected model file does not exist.")
        if not 4096 <= context_size <= 262_144:
            raise ValueError("context_size must be between 4096 and 262144.")
        if threads is None:
            threads = max(1, min(os.cpu_count() or 1, 8))
        if not 1 <= threads <= 1024:
            raise ValueError("threads must be between 1 and 1024.")
        if reasoning not in {"off", "on", "auto"}:
            raise ValueError("reasoning must be off, on or auto.")
        with self._lock:
            if (
                self.process is not None
                and self.process.poll() is None
                and self.model_path == model
                and self.endpoint
            ):
                self._touch()
                return self.endpoint
            self.stop()
            port = _free_loopback_port()
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            arguments = [
                str(installation.server_path),
                "--model",
                str(model),
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
                "--ctx-size",
                str(context_size),
                "--threads",
                str(threads),
                "--n-gpu-layers",
                str(gpu_layers),
                "--reasoning",
                reasoning,
                "--reasoning-format",
                "none",
                "--no-webui",
                "--cors-origins",
                "localhost",
                "--no-cors-credentials",
                "--jinja",
                "--alias",
                model_alias or model.stem,
                "--log-verbosity",
                "2",
            ]
            runtime_dirs = _runtime_library_directories(installation)
            environment = os.environ.copy()
            self.session_api_key = secrets.token_urlsafe(32)
            environment['LLAMA_API_KEY'] = self.session_api_key
            if runtime_dirs:
                environment["PATH"] = os.pathsep.join(runtime_dirs) + os.pathsep + environment.get("PATH", "")
            try:
                with self.log_path.open("ab") as log:
                    self.process = subprocess.Popen(
                        arguments,
                        stdin=subprocess.DEVNULL,
                        stdout=log,
                        stderr=subprocess.STDOUT,
                        cwd=installation.server_path.parent,
                        env=environment,
                        creationflags=(
                            subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
                        ),
                    )
            except OSError as exc:
                raise RuntimeStartError("Could not start the managed local inference engine.") from exc
            self.model_path = model
            self.endpoint = f"http://127.0.0.1:{port}/v1"
            self.backend = installation.backend
            self.version = LLAMA_CPP_RELEASE
            self.loaded_at = time.monotonic()
            if not _wait_for_server(self.process, self.endpoint, readiness_timeout):
                detail = _read_log_tail(self.log_path)
                self.stop()
                raise RuntimeStartError(
                    "The local inference engine did not become ready."
                    + (f"\n{detail}" if detail else "")
                )
            self._touch()
            self._start_idle_monitor()
            return self.endpoint

    def stop(self) -> None:
        with self._lock:
            process = self.process
            self.process = None
            self.endpoint = None
            self.session_api_key = None
            self.version = None
            self.model_path = None
            self.backend = None
            self.loaded_at = None
            if process is not None and process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
            if self._monitor is not None and self._monitor is not threading.current_thread():
                self._stop_monitor.set()
                self._monitor.join(timeout=2)
                self._monitor = None

    def close(self) -> None:
        self.stop()

    def touch(self) -> None:
        with self._lock:
            self._touch()

    def status(self) -> dict[str, str | float | None]:
        with self._lock:
            running = self.process is not None and self.process.poll() is None
            return {
                "state": "loaded" if running else "unloaded",
                "model": str(self.model_path) if running and self.model_path else None,
                "backend": self.backend if running else None,
                "version": self.version if running else None,
                "endpoint": self.endpoint if running else None,
                "loaded_at": self.loaded_at,
                "idle_seconds": time.monotonic() - self.last_activity if running else None,
            }

    def _touch(self) -> None:
        self.last_activity = time.monotonic()

    def _start_idle_monitor(self) -> None:
        if self.idle_unload_seconds == 0:
            return
        self._stop_monitor.clear()
        self._monitor = threading.Thread(
            target=self._monitor_idle, name="CleanText-Llama-Idle", daemon=True
        )
        self._monitor.start()

    def _monitor_idle(self) -> None:
        while not self._stop_monitor.wait(10):
            with self._lock:
                if self.process is None or self.process.poll() is not None:
                    return
                if time.monotonic() - self.last_activity >= self.idle_unload_seconds:
                    self.stop()
                    return


def _free_loopback_port() -> int:
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        return int(server.getsockname()[1])


def _wait_for_server(
    process: subprocess.Popen[bytes], endpoint: str, timeout_seconds: float
) -> bool:
    deadline = time.monotonic() + timeout_seconds
    url = endpoint.rsplit("/v1", maxsplit=1)[0] + "/health"
    with httpx.Client(timeout=httpx.Timeout(1, connect=0.5), trust_env=False) as client:
        while time.monotonic() < deadline:
            if process.poll() is not None:
                return False
            try:
                response = client.get(url)
                if response.status_code == 200:
                    payload = response.json()
                    if payload.get("status") == "ok":
                        return True
            except (httpx.HTTPError, ValueError):
                pass
            time.sleep(0.5)
    return False


def _runtime_library_directories(installation: RuntimeInstallation) -> list[str]:
    directories = {str(installation.server_path.parent)}
    for path in installation.runtime_directory.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".dll", ".so", ".dylib"}:
            directories.add(str(path.parent))
    return sorted(directories)


def _read_log_tail(path: Path, maximum: int = 12_000) -> str:
    try:
        with path.open("rb") as stream:
            stream.seek(max(0, path.stat().st_size - maximum))
            return stream.read().decode("utf-8", errors="replace").strip()
    except OSError:
        return ""
