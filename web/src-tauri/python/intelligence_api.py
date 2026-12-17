"""Native bridge to the Phase 1 intelligence services."""

from __future__ import annotations

import json
import os
import shutil
from collections.abc import Callable, Mapping
from contextlib import closing
from dataclasses import asdict
from pathlib import Path
from threading import Event
from typing import Any

from legacy_preferences import legacy_models_directory, profile_override
from platformdirs import user_config_path, user_data_path

from cleantext_studio.intelligence.downloads import (
    DownloadControl,
    DownloadError,
    DownloadProgress,
    sha256_file,
)
from cleantext_studio.intelligence.hardware import detect_hardware, recommended_model
from cleantext_studio.intelligence.local_ai import LocalAIManager
from cleantext_studio.intelligence.model_manager import ModelMetadataError
from cleantext_studio.intelligence.templates import PromptTemplateStore
from cleantext_studio.intelligence.text_tasks import split_text_for_context
from cleantext_studio.llm.config_store import ProviderConfigStore
from cleantext_studio.llm.credentials import CredentialStore
from cleantext_studio.llm.exceptions import LLMError, UserCancelledError
from cleantext_studio.llm.local_provider import LocalLlamaProvider
from cleantext_studio.llm.models import ProviderConfig, ProviderType
from cleantext_studio.llm.registry import create_provider

EventSink = Callable[[dict[str, Any]], None]


class IntelligenceError(RuntimeError):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


class IntelligenceService:
    def __init__(self, data: Path | None = None, config: Path | None = None) -> None:
        data_override = data or profile_override("CLEANTEXT_DATA_HOME")
        config_override = config or profile_override("CLEANTEXT_CONFIG_HOME")
        self.data = data_override or user_data_path("CleanText Studio", appauthor=False)
        self.config = config_override or user_config_path("CleanText Studio", appauthor=False)
        self.preferences = self.config / "intelligence-ui.json"
        self.settings = self._read_preferences()
        directory = self.settings.get("modelsDirectory")
        model_path = Path(directory) if isinstance(directory, str) else None
        if model_path is None and data_override is None and config_override is None:
            model_path = legacy_models_directory()
        self.local = LocalAIManager(self.data, models_directory=model_path)
        provider_path = self.config / "providers.json" if config_override else None
        self.providers = ProviderConfigStore(provider_path)
        self.credentials = CredentialStore()
        self.active_id: str | None = None

    def _read_preferences(self) -> dict[str, Any]:
        if not self.preferences.exists():
            return {}
        value = json.loads(self.preferences.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise IntelligenceError("invalid_settings")
        return value

    def _save_preferences(self) -> None:
        self.config.mkdir(parents=True, exist_ok=True)
        temporary = self.preferences.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.settings, indent=2), encoding="utf-8")
        temporary.replace(self.preferences)

    def _ensure_network(self) -> None:
        if self.settings.get("network", True) is False:
            raise IntelligenceError("network_disabled")

    def catalog(self) -> dict[str, Any]:
        status = self.local.status()
        loaded_id = self.active_id if status.get("state") == "loaded" else None
        hardware = detect_hardware()
        recommendation, _ = recommended_model(hardware)
        models = [
            {
                "id": model.descriptor.id,
                "provider": "local",
                "name": model.descriptor.name,
                "parameterCount": model.descriptor.parameters,
                "quantization": model.descriptor.quantization,
                "sizeBytes": model.size_bytes,
                "installed": model.installed,
                "lifecycle": "ready" if model.descriptor.id == loaded_id else "available",
                "license": model.descriptor.license,
                "source": model.descriptor.gguf_url,
                "revision": model.descriptor.gguf_revision,
                "recommended": model.descriptor.id == recommendation,
            }
            for model in self.local.list_models()
        ]
        configured = self.providers.load()
        models.extend(
            {
                "id": "provider:" + provider.name,
                "provider": provider.provider_type.value,
                "name": provider.name + " · " + provider.model,
                "installed": True,
                "lifecycle": "ready" if self.settings.get("network", True) and self.credentials.get(provider.credential_name) else "available",
            }
            for provider in configured
            if provider.provider_type != ProviderType.LOCAL
        )
        return {
            "models": models,
            "network": self.settings.get("network", True),
            "backends": list(hardware.installed_backends),
            "runtime": {key: status.get(key) for key in ("state", "backend", "version")},
        }

    def _configure_provider(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        try:
            config = ProviderConfig.model_validate(payload.get("config"))
            if config.provider_type == ProviderType.LOCAL:
                raise ValueError("Use the model manager for local inference.")
            if config.custom_headers:
                raise ValueError("The UI stores only standard provider metadata.")
        except ValueError as exc:
            raise IntelligenceError("invalid_provider") from exc
        providers = self.providers.load()
        previous = next((entry for entry in providers if entry.name == config.name), None)
        secret = payload.get("secret")
        replacement = secret.strip() if isinstance(secret, str) else ""
        if previous and not replacement and (
            previous.provider_type != config.provider_type or previous.base_url != config.base_url
        ):
            raise IntelligenceError("credential_missing")
        # The caller cannot request a legacy credential by injecting a scope.
        config.credential_scope = previous.credential_scope if previous and not replacement else "endpoint"
        persistent = None
        if replacement:
            persistent = self.credentials.save(config.credential_name, replacement)
        current = [provider for provider in providers if provider.name != config.name]
        self.providers.save([*current, config])
        return {"persistent": persistent}

    def _provider(self, model_id: str):
        if model_id.startswith("provider:"):
            self._ensure_network()
            config = next((item for item in self.providers.load() if item.name == model_id[9:]), None)
            if config is None or config.provider_type == ProviderType.LOCAL:
                raise IntelligenceError("model_not_found")
            secret = self.credentials.get(config.credential_name)
            if not secret:
                raise IntelligenceError("credential_missing")
            return create_provider(config, secret)
        if self.active_id != model_id or self.local.status().get("state") != "loaded":
            raise IntelligenceError("model_not_loaded")
        return self.local.active_provider(model_id)

    def handle(self, operation: str, payload: Mapping[str, Any], cancelled: Event, emit: EventSink) -> Any:
        if operation == "intelligence.catalog":
            return self.catalog()
        if operation == "intelligence.data":
            model_path = self.local.models.models_directory
            usage = shutil.disk_usage(next((path for path in (model_path, *model_path.parents) if path.is_dir()), self.data.anchor))
            hardware = detect_hardware()
            return {
                "path": str(model_path), "freeBytes": usage.free,
                "storageBytes": sum(model.size_bytes or 0 for model in self.local.list_models() if model.installed),
                "hardware": asdict(hardware),
            }
        if operation == "intelligence.network":
            value = payload.get("enabled")
            if not isinstance(value, bool):
                raise IntelligenceError("invalid_request")
            self.settings["network"] = value
            self._save_preferences()
            return self.catalog()
        if operation == "intelligence.modelDirectory":
            value = payload.get("path")
            if not isinstance(value, str) or not Path(value).is_absolute():
                raise IntelligenceError("invalid_request")
            path = Path(value)
            path.mkdir(parents=True, exist_ok=True)
            self.local.unload()
            self.active_id = None
            self.local.set_models_directory(path)
            self.settings["modelsDirectory"] = str(path)
            self._save_preferences()
            return self.catalog()
        if operation == "intelligence.providerSave":
            return self._configure_provider(payload)
        if operation == "intelligence.legacyTemplates":
            templates = PromptTemplateStore(self.config / "prompt_templates.json").load()
            return [
                {"id": item.id, "title": item.name, "body": item.structure, "variables": list(item.variables),
                 "description": item.description, "scenario": item.scenario, "version": item.version,
                 "favorite": item.favorite}
                for item in templates[:500]
            ]
        if operation == "intelligence.providers":
            return [item.model_dump(mode="json", exclude={"custom_headers", "credential_scope"}) for item in self.providers.load()]
        model_id = payload.get("modelId")
        if not isinstance(model_id, str):
            raise IntelligenceError("invalid_request")
        if operation == "intelligence.providerRemove" and model_id.startswith("provider:"):
            name = model_id[9:]
            providers = self.providers.load()
            selected = next((entry for entry in providers if entry.name == name), None)
            if selected is None:
                raise IntelligenceError("model_not_found")
            self.providers.save([item for item in providers if item.name != name])
            self.credentials.delete(selected.credential_name)
            return self.catalog()
        if operation == "intelligence.providerTest" and model_id.startswith("provider:"):
            provider = self._provider(model_id)
            provider.test_connection()
            return {"models": provider.list_models()}
        if operation == "intelligence.tokenize":
            provider = self._provider(model_id)
            texts = payload.get("texts")
            if (
                not isinstance(provider, LocalLlamaProvider)
                or not isinstance(texts, list)
                or not 1 <= len(texts) <= 8
                or any(not isinstance(text, str) or len(text) > 200_000 for text in texts)
            ):
                raise IntelligenceError("invalid_request")
            return {"counts": provider.count_tokens(texts)}
        if operation == "intelligence.generate":
            return self._generate(model_id, payload, cancelled, emit)
        if operation == "intelligence.download":
            self._ensure_network()
            self.local.download_model(model_id, control=_control(cancelled), progress=lambda event: _progress(event, "downloading", emit))
        elif operation == "intelligence.verify":
            model = self.local.models.describe(model_id)
            if model.path is None or not model.sha256 or sha256_file(model.path) != model.sha256:
                raise IntelligenceError("checksum_mismatch")
        elif operation == "intelligence.load":
            # A cached runtime may start offline. With network disabled, the installer
            # is only allowed to look at an already installed runtime.
            backend = payload.get("backend", "cpu")
            if not isinstance(backend, str) or backend not in {"cpu", *detect_hardware().installed_backends}:
                raise IntelligenceError("invalid_request")
            self.local.activate_model(
                model_id, backend=backend, threads=max(1, min(4, (os.cpu_count() or 2) - 2)),
                control=_control(cancelled),
                allow_download=self.settings.get("network", True),
                progress=lambda _asset, event: _progress(event, "installing_runtime", emit),
            )
            self.active_id = model_id
        elif operation == "intelligence.unload":
            self.local.unload()
            self.active_id = None
        elif operation == "intelligence.remove":
            if self.active_id == model_id:
                self.local.unload()
                self.active_id = None
            self.local.models.uninstall(model_id)
        else:
            raise IntelligenceError("unsupported_operation")
        return self.catalog()

    def _generate(self, model_id: str, payload: Mapping[str, Any], cancelled: Event, emit: EventSink) -> dict[str, Any]:
        system, text = payload.get("system"), payload.get("text")
        if not isinstance(system, str) or not isinstance(text, str) or not text.strip() or len(system) > 30_000:
            raise IntelligenceError("invalid_request")
        provider = self._provider(model_id)
        if len(text) > 150_000:
            raise IntelligenceError("resource_limit")
        chunk_size = 5000 if model_id.startswith("qwen") else 20_000
        chunks = split_text_for_context(text, max_characters=chunk_size) if payload.get("segment") else []
        if not chunks and len(text) > chunk_size and model_id.startswith("qwen"):
            raise IntelligenceError("context_limit")
        portions = [chunk.text for chunk in chunks] or [text]
        temperature = payload.get("temperature")
        limit = payload.get("maxTokens")
        temperature = min(1.0, max(0.0, float(temperature))) if isinstance(temperature, (int, float)) else None
        limit = min(provider.config.max_output_tokens, max(128, limit)) if isinstance(limit, int) else None
        results: list[str] = []
        usage: dict[str, int] = {}
        for index, part in enumerate(portions):
            if cancelled.is_set():
                raise UserCancelledError("Cancelled")
            if index:
                emit({"event": "delta", "text": "\n\n"})
            output: list[str] = []
            # Provider streaming keeps credentials and transport outside the WebView.
            response = provider.generate_text(system, part, max_tokens=limit, temperature=temperature)
            with closing(response):
                for delta in response:
                    if cancelled.is_set():
                        provider.cancel()
                        raise UserCancelledError("Cancelled")
                    output.append(delta)
                    emit({"event": "delta", "text": delta})
            results.append("".join(output))
            for key, value in getattr(provider, "last_usage", {}).items():
                usage[key] = usage.get(key, 0) + value
        output_text = "\n\n".join(results)
        if not output_text.strip():
            raise IntelligenceError("invalid_response")
        return {"text": output_text, "modelId": model_id, "usage": usage or None}

    def close(self) -> None:
        self.local.close()


def _control(cancelled: Event) -> DownloadControl:
    control = DownloadControl()
    control.bind_cancellation(cancelled)
    return control


def _progress(event: DownloadProgress, phase: str, emit: EventSink) -> None:
    emit({"event": "progress", "phase": phase, "percent": event.fraction * 100,
          "completedBytes": event.received_bytes, "totalBytes": event.total_bytes})


def intelligence_error(exc: Exception, cancelled: Event) -> str:
    if cancelled.is_set() or isinstance(exc, UserCancelledError):
        return "cancelled"
    if isinstance(exc, IntelligenceError):
        return exc.code
    if isinstance(exc, (DownloadError, ModelMetadataError)):
        return "download_failed"
    if isinstance(exc, LLMError):
        return {"AuthenticationError": "authentication", "RateLimitError": "rate_limited",
                "NetworkError": "offline", "ModelNotFoundError": "model_not_found",
                "RequestTimeoutError": "engine_timeout"}.get(type(exc).__name__, "provider_unavailable")
    if isinstance(exc, FileNotFoundError):
        return "model_not_found"
    if isinstance(exc, ValueError):
        return "invalid_request"
    return "engine_failure"
