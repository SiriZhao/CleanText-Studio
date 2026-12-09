from __future__ import annotations

import threading
from collections.abc import Callable
from pathlib import Path

import httpx

from cleantext_studio.intelligence.downloads import DownloadControl, DownloadProgress
from cleantext_studio.intelligence.hardware import detect_hardware, recommended_model
from cleantext_studio.intelligence.model_manager import ManagedModel, ModelManager
from cleantext_studio.intelligence.runtime import (
    LlamaRuntime,
    RuntimeInstallation,
    RuntimeInstaller,
    RuntimeStartError,
)
from cleantext_studio.llm.local_provider import LocalLlamaProvider
from cleantext_studio.llm.models import ProviderConfig, ProviderType


class LocalAIManager:
    """Coordinate model files, the one-model runtime, and the local provider."""

    def __init__(
        self,
        data_directory: Path,
        *,
        models_directory: Path | None = None,
        idle_unload_seconds: int = 600,
        client: httpx.Client | None = None,
    ) -> None:
        self.data_directory = data_directory
        self.models = ModelManager(
            data_directory,
            models_directory=models_directory,
            client=client,
        )
        self.runtimes = RuntimeInstaller(
            data_directory / "runtime",
            data_directory / "cache" / "llama.cpp",
            client=client,
        )
        self.runtime = LlamaRuntime(
            data_directory / "logs" / "llama-server.log",
            idle_unload_seconds=idle_unload_seconds,
        )
        self._client = client
        self._lock = threading.RLock()
        self._active_model_id: str | None = None
        self._active_provider: LocalLlamaProvider | None = None

    def list_models(self) -> list[ManagedModel]:
        return self.models.list_models()

    def recommendation(self) -> tuple[str, str]:
        return recommended_model(detect_hardware())

    def download_model(
        self,
        model_id: str,
        *,
        revision: str | None = None,
        control: DownloadControl | None = None,
        progress: Callable[[DownloadProgress], None] | None = None,
    ) -> ManagedModel:
        return self.models.install(
            model_id,
            revision=revision,
            control=control,
            progress=progress,
        )

    def set_models_directory(self, directory: Path) -> None:
        self.models.set_models_directory(directory)

    def install_runtime(
        self,
        *,
        backend: str = "auto",
        control: DownloadControl | None = None,
        progress: Callable[[str, DownloadProgress], None] | None = None,
    ) -> RuntimeInstallation:
        errors: list[str] = []
        for candidate in self._backend_candidates(backend):
            try:
                return self.runtimes.install(
                    candidate,
                    control=control,
                    progress=progress,
                )
            except Exception as exc:
                errors.append(f"{candidate}: {exc}")
                if backend != "auto" or control and control.cancelled:
                    raise
        raise RuntimeStartError("Could not install a local inference engine. " + " | ".join(errors))

    def activate_model(
        self,
        model_id: str,
        *,
        backend: str = "auto",
        context_size: int = 8192,
        threads: int | None = None,
        gpu_layers: int | str = "auto",
        control: DownloadControl | None = None,
        allow_download: bool = True,
        progress: Callable[[str, DownloadProgress], None] | None = None,
    ) -> LocalLlamaProvider:
        model = self.models.describe(model_id)
        if not model.installed or model.path is None:
            raise FileNotFoundError(f"{model.descriptor.name} is not installed.")
        with self._lock:
            if self._active_model_id != model_id:
                self.runtime.stop()
                self._active_provider = None
            errors: list[str] = []
            for candidate in self._backend_candidates(backend):
                try:
                    active_backend = self.runtime.status().get("backend")
                    if active_backend is not None and active_backend != candidate:
                        self.runtime.stop()
                    installation = self.runtimes.install(
                        candidate,
                        control=control,
                        progress=progress,
                        allow_download=allow_download,
                    )
                    endpoint = self.runtime.start(
                        installation,
                        model.path,
                        context_size=context_size,
                        threads=threads,
                        gpu_layers=gpu_layers if candidate != "cpu" else 0,
                        model_alias=model.path.stem,
                    )
                    self._active_model_id = model_id
                    config = ProviderConfig(
                        name=f"CleanText {model.descriptor.name}",
                        provider_type=ProviderType.LOCAL,
                        base_url=endpoint,
                        model=model.descriptor.name,
                        timeout=600,
                        max_output_tokens=2048,
                        temperature=0.3,
                        structured_output=True,
                    )
                    self._active_provider = LocalLlamaProvider(config, self.runtime)
                    return self._active_provider
                except RuntimeStartError as exc:
                    errors.append(f"{candidate}: {exc}")
                    self.runtime.stop()
                    if backend != "auto":
                        raise
                except Exception as exc:
                    errors.append(f"{candidate}: {exc}")
                    self.runtime.stop()
                    if backend != "auto" or control and control.cancelled:
                        raise
            raise RuntimeStartError(
                "No managed inference backend could load the selected model. "
                + " | ".join(errors)
            )

    def unload(self) -> None:
        with self._lock:
            self.runtime.stop()
            self._active_model_id = None
            self._active_provider = None

    def active_provider(self, model_id: str) -> LocalLlamaProvider:
        with self._lock:
            if (
                self._active_model_id != model_id
                or self._active_provider is None
                or self.runtime.status().get("state") != "loaded"
            ):
                raise RuntimeStartError(
                    "Load this model in Model Manager before generating text."
                )
            return LocalLlamaProvider(self._active_provider.config, self.runtime)

    def status(self) -> dict[str, str | float | None]:
        return self.runtime.status()

    def close(self) -> None:
        self.unload()

    @staticmethod
    def _backend_candidates(preference: str) -> tuple[str, ...]:
        if preference in {"cpu", "cuda", "vulkan"}:
            return (preference,)
        if preference != "auto":
            raise ValueError(f"Unsupported backend preference: {preference}")
        import sys

        if sys.platform == "darwin":
            return ("metal",)
        hardware = detect_hardware()
        candidates: list[str] = []
        if any(gpu.vendor == "NVIDIA" for gpu in hardware.gpus):
            candidates.append("cuda")
        if any(gpu.vendor in {"Intel", "AMD"} for gpu in hardware.gpus):
            candidates.append("vulkan")
        candidates.append("cpu")
        return tuple(dict.fromkeys(candidates))
