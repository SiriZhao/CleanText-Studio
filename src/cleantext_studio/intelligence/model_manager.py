from __future__ import annotations

import json
import os
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import cast

import httpx

from .downloads import DownloadControl, DownloadProgress, download_resumable, sha256_file
from .model_catalog import MODEL_BY_ID, ModelDescriptor, get_model


class ModelMetadataError(RuntimeError):
    pass


@dataclass(slots=True, frozen=True)
class RemoteModelFile:
    model_id: str
    revision: str
    filename: str
    size_bytes: int
    sha256: str
    download_url: str


@dataclass(slots=True, frozen=True)
class ManagedModel:
    descriptor: ModelDescriptor
    path: Path | None
    size_bytes: int | None
    sha256: str | None
    source: str

    @property
    def installed(self) -> bool:
        return self.path is not None and self.path.is_file()


class ModelManager:
    """Manage built-in GGUF downloads without placing weights in the app package."""

    def __init__(
        self,
        data_directory: Path,
        *,
        models_directory: Path | None = None,
        client: httpx.Client | None = None,
    ) -> None:
        self.data_directory = data_directory
        self.models_directory = models_directory or data_directory / "models"
        self.download_cache = data_directory / "cache" / "downloads"
        self.registry_path = data_directory / "models.json"
        self._client = client

    def describe(self, model_id: str) -> ManagedModel:
        descriptor = get_model(model_id)
        registered = self._load_registry().get(model_id)
        if registered:
            raw_path = registered.get("path")
            if not isinstance(raw_path, str):
                raise ValueError("Local model registry contains an invalid path.")
            path = Path(raw_path)
            raw_size = registered.get("size_bytes")
            size = raw_size if isinstance(raw_size, int) else descriptor.gguf_size_bytes
            raw_sha256 = registered.get("sha256")
            sha256 = raw_sha256 if isinstance(raw_sha256, str) else None
            return ManagedModel(
                descriptor,
                path if path.is_file() else None,
                size,
                sha256,
                "imported",
            )
        path = self.models_directory / model_id / descriptor.gguf_filename
        metadata = path.with_name(path.name + ".json")
        details = self._read_model_metadata(metadata)
        metadata_sha256 = descriptor.gguf_sha256
        if details:
            raw_metadata_sha256 = details.get("sha256")
            if isinstance(raw_metadata_sha256, str):
                metadata_sha256 = raw_metadata_sha256
        return ManagedModel(
            descriptor,
            path if path.is_file() else None,
            path.stat().st_size if path.is_file() else descriptor.gguf_size_bytes,
            metadata_sha256,
            "managed",
        )

    def list_models(self) -> list[ManagedModel]:
        return [self.describe(model.id) for model in MODEL_BY_ID.values()]

    def resolve_remote_file(
        self, model_id: str, *, revision: str | None = None
    ) -> RemoteModelFile:
        descriptor = get_model(model_id)
        selected_revision = revision or descriptor.gguf_revision
        client, own_client = self._client_for_request()
        try:
            endpoint = (
                f"https://huggingface.co/api/models/{descriptor.gguf_repository}"
                f"/revision/{selected_revision}?blobs=true"
            )
            response = client.get(endpoint)
            response.raise_for_status()
            payload = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise ModelMetadataError("Could not read model source metadata from Hugging Face.") from exc
        finally:
            if own_client:
                client.close()
        resolved_revision = payload.get("sha")
        if not isinstance(resolved_revision, str) or not re.fullmatch(
            r"[0-9a-f]{40,64}", resolved_revision
        ):
            raise ModelMetadataError("Model source did not provide a pinned repository revision.")
        siblings = payload.get("siblings", [])
        entry = next(
            (item for item in siblings if item.get("rfilename") == descriptor.gguf_filename),
            None,
        )
        if not isinstance(entry, dict):
            raise ModelMetadataError(
                f"Model file was not found in {descriptor.gguf_repository}."
            )
        lfs = entry.get("lfs") or {}
        raw_hash = (
            lfs.get("sha256")
            or lfs.get("oid")
            or entry.get("sha256")
            or entry.get("oid")
        )
        sha256 = raw_hash.removeprefix("sha256:") if isinstance(raw_hash, str) else ""
        size = entry.get("size") or lfs.get("size")
        if (
            not isinstance(size, int)
            or size <= 0
            or not re.fullmatch(r"[0-9a-fA-F]{64}", sha256)
        ):
            raise ModelMetadataError(
                "Model source metadata is missing the exact file size or SHA256."
            )
        if revision is None and (
            size != descriptor.gguf_size_bytes
            or sha256.lower() != descriptor.gguf_sha256.lower()
        ):
            raise ModelMetadataError(
                "Pinned model size or SHA256 no longer matches the published source."
            )
        return RemoteModelFile(
            model_id=model_id,
            revision=resolved_revision,
            filename=descriptor.gguf_filename,
            size_bytes=size,
            sha256=sha256.lower(),
            download_url=(
                f"https://huggingface.co/{descriptor.gguf_repository}"
                f"/resolve/{resolved_revision}/{descriptor.gguf_filename}"
            ),
        )

    def install(
        self,
        model_id: str,
        *,
        control: DownloadControl | None = None,
        progress: Callable[[DownloadProgress], None] | None = None,
        revision: str | None = None,
    ) -> ManagedModel:
        remote = self.resolve_remote_file(model_id, revision=revision)
        destination = self.models_directory / model_id / remote.filename
        installed = download_resumable(
            remote.download_url,
            destination,
            expected_size=remote.size_bytes,
            expected_sha256=remote.sha256,
            client=self._client,
            control=control,
            progress=progress,
        )
        self._write_model_metadata(
            installed.with_name(installed.name + ".json"),
            {
                "schema_version": 1,
                "model_id": model_id,
                "source_model": get_model(model_id).source_model,
                "repository": get_model(model_id).gguf_repository,
                "revision": remote.revision,
                "filename": remote.filename,
                "size_bytes": remote.size_bytes,
                "sha256": remote.sha256,
                "quantization": get_model(model_id).quantization,
                "license": get_model(model_id).license,
            },
        )
        return self.describe(model_id)

    def import_gguf(self, model_id: str, source: Path) -> ManagedModel:
        descriptor = get_model(model_id)
        source = source.resolve(strict=True)
        if not source.is_file() or source.stat().st_size < 4:
            raise ValueError("Choose a valid GGUF model file.")
        with source.open("rb") as stream:
            if stream.read(4) != b"GGUF":
                raise ValueError("The selected file does not have a GGUF header.")
        digest = sha256_file(source)
        registry = self._load_registry()
        registry[model_id] = {
            "path": str(source),
            "size_bytes": source.stat().st_size,
            "sha256": digest,
            "source": "user-import",
            "model_name": descriptor.name,
        }
        self._save_registry(registry)
        return self.describe(model_id)

    def set_models_directory(self, directory: Path) -> None:
        resolved = directory.expanduser().resolve()
        if resolved == self.data_directory.resolve() or self.data_directory.resolve() in resolved.parents:
            raise ValueError("Choose a dedicated model storage directory.")
        resolved.mkdir(parents=True, exist_ok=True)
        self.models_directory = resolved

    def uninstall(self, model_id: str) -> None:
        registry = self._load_registry()
        if model_id in registry:
            registry.pop(model_id)
            self._save_registry(registry)
            return
        get_model(model_id)
        model_directory = self.models_directory / model_id
        if model_directory.exists():
            root = self.models_directory.resolve()
            target = model_directory.resolve()
            if root not in target.parents:
                raise ValueError("Refusing to remove a model outside the managed model directory.")
            import shutil

            shutil.rmtree(target)
        self._save_registry(registry)

    def _client_for_request(self) -> tuple[httpx.Client, bool]:
        if self._client is not None:
            return self._client, False
        return (
            httpx.Client(
                follow_redirects=True,
                timeout=httpx.Timeout(connect=20, read=60, write=60, pool=20),
                headers={"User-Agent": "CleanText-Studio/3.0.0"},
            ),
            True,
        )

    def _load_registry(self) -> dict[str, dict[str, str | int]]:
        if not self.registry_path.exists():
            return {}
        payload = json.loads(self.registry_path.read_text(encoding="utf-8"))
        if payload.get("schema_version") != 1 or not isinstance(payload.get("models"), dict):
            raise ValueError("Unsupported local model registry.")
        return cast(dict[str, dict[str, str | int]], payload["models"])

    def _save_registry(self, models: dict[str, dict[str, str | int]]) -> None:
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.registry_path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps({"schema_version": 1, "models": models}, indent=2),
            encoding="utf-8",
        )
        os.replace(temporary, self.registry_path)

    @staticmethod
    def _read_model_metadata(path: Path) -> dict[str, str | int] | None:
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if data.get("schema_version") == 1 else None

    @staticmethod
    def _write_model_metadata(path: Path, data: dict[str, str | int]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_text(json.dumps(data, indent=2), encoding="utf-8")
        os.replace(temporary, path)
