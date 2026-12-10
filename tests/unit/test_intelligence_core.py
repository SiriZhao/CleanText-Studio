from __future__ import annotations

import hashlib
import json
import platform
import sys
import zipfile
from pathlib import Path

import httpx
import pytest

from cleantext_studio.intelligence.downloads import (
    DownloadCancelled,
    DownloadControl,
    DownloadError,
    download_resumable,
)
from cleantext_studio.intelligence.hardware import (
    GPUInfo,
    HardwareSnapshot,
    recommended_model,
)
from cleantext_studio.intelligence.model_catalog import SUPPORTED_MODELS, get_model
from cleantext_studio.intelligence.model_manager import ModelManager
from cleantext_studio.intelligence.prompt_studio import (
    OptimizationLevel,
    PromptOptions,
    PromptScenario,
    PromptStudio,
    extract_protected_constraints,
)
from cleantext_studio.intelligence.runtime import (
    _PINNED_COMMIT,
    LLAMA_CPP_RELEASE,
    RuntimeInstaller,
    RuntimeInstallError,
    _asset_names,
    _safe_extract,
    _verify_server,
)
from cleantext_studio.intelligence.templates import (
    PromptTemplate,
    PromptTemplateStore,
)


def test_builtin_models_are_two_pinned_q4_k_m_files() -> None:
    assert [model.parameters for model in SUPPORTED_MODELS] == ["2B", "4B"]
    assert {model.quantization for model in SUPPORTED_MODELS} == {"Q4_K_M"}
    assert all(len(model.gguf_sha256) == 64 for model in SUPPORTED_MODELS)
    assert all(model.gguf_size_bytes > 1_000_000_000 for model in SUPPORTED_MODELS)
    assert get_model("qwen3.5-2b-q4km").tier == "Lite"
    assert get_model("qwen3.5-4b-q4km").tier == "Standard"
    with pytest.raises(ValueError, match="Unsupported built-in model"):
        get_model("unapproved-model")


def test_constraint_extraction_preserves_paths_versions_flags_and_quantities() -> None:
    source = (
        r"Workspace: E:\Work\CleanText-Studio; edit src/app.py; "
        "release v3.0.0-rc1, keep --gpu-layers=24, 8192 tokens and 500 ms."
    )

    values = extract_protected_constraints(source)

    for value in (
        r"E:\Work\CleanText-Studio",
        "src/app.py",
        "v3.0.0-rc1",
        "--gpu-layers=24",
        "8192 tokens",
        "500 ms",
    ):
        assert value in values
    assert len(values) == len(set(values))


@pytest.mark.parametrize("scenario", list(PromptScenario))
def test_deterministic_prompt_contains_source_and_scenario_guidance(
    scenario: PromptScenario,
) -> None:
    source = (
        "Build a parser in E:\\workspace\\app.py for version 4.2.1. "
        "Keep --limit=25 and report the checksum."
    )

    result = PromptStudio().optimize(
        source,
        PromptOptions(scenario=scenario, level=OptimizationLevel.DEEP),
    )

    assert source in result.prompt
    assert f"## {scenario.value.replace('_', ' ')}" not in result.prompt
    assert result.protected_constraints
    assert "Suggestions" in result.prompt
    assert result.original_token_estimate == (len(source) + 3) // 4


def test_prompt_studio_does_not_add_unrequested_acceptance_by_default() -> None:
    result = PromptStudio().optimize(
        "Rewrite the supplied paragraph.",
        PromptOptions(scenario=PromptScenario.CODING, level=OptimizationLevel.LIGHT),
    )
    assert "Rewrite the supplied paragraph." in result.prompt
    assert "acceptance checks" not in result.prompt


def test_prompt_template_round_trip_and_variable_validation(tmp_path: Path) -> None:
    path = tmp_path / "templates.json"
    store = PromptTemplateStore(path)
    template = PromptTemplate(
        id="user.release-check",
        name="Release check",
        version="1.0.0",
        author="Tester",
        scenario="coding",
        language="en",
        structure="Review {{workspace}} and confirm {{version}}.",
        variables=("workspace", "version"),
    )

    store.save([template])

    assert store.load()[0] == template
    assert template.render({"workspace": "E:/repo", "version": "3.0.0"}) == (
        "Review E:/repo and confirm 3.0.0."
    )
    with pytest.raises(ValueError, match="Missing template values"):
        template.render({"workspace": "E:/repo"})


def test_prompt_template_import_rejects_executable_fields(tmp_path: Path) -> None:
    source = tmp_path / "unsafe.json"
    source.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "templates": [
                    {
                        "id": "user.unsafe",
                        "name": "Unsafe",
                        "version": "1",
                        "author": "unknown",
                        "scenario": "custom",
                        "language": "en",
                        "structure": "Hello",
                        "variables": [],
                        "actions": {"execute": "whoami"},
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="executable fields"):
        PromptTemplateStore(tmp_path / "templates.json").import_file(source)


def test_prompt_template_store_keeps_official_templates_read_only(tmp_path: Path) -> None:
    store = PromptTemplateStore(tmp_path / "templates.json")
    official = store.load_official()
    assert official
    assert all(template.official for template in official)
    with pytest.raises(ValueError, match="Official templates"):
        store.save(official)


def test_download_resumable_verifies_hash_and_publishes_atomically(tmp_path: Path) -> None:
    content = b"verified-model-data"
    digest = hashlib.sha256(content).hexdigest()
    transport = httpx.MockTransport(
        lambda request: httpx.Response(
            200,
            content=content,
            request=request,
        )
    )
    destination = tmp_path / "model.gguf"
    with httpx.Client(transport=transport) as client:
        result = download_resumable(
            "https://models.example/model.gguf",
            destination,
            expected_size=len(content),
            expected_sha256=digest,
            client=client,
            chunk_size=4,
        )

    assert result.read_bytes() == content
    assert not destination.with_name("model.gguf.part").exists()


def test_download_resumable_retries_dropped_stream_with_http_range(
    tmp_path: Path,
) -> None:
    content = b"resumable-model-content"
    prefix = content[:8]
    digest = hashlib.sha256(content).hexdigest()
    requests: list[httpx.Request] = []

    class InterruptedStream(httpx.SyncByteStream):
        def __iter__(self):
            yield prefix
            raise httpx.ReadError("simulated connection reset")

        def close(self) -> None:
            pass

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(
                200,
                headers={"content-length": str(len(content))},
                stream=InterruptedStream(),
                request=request,
            )
        assert request.headers["range"] == f"bytes={len(prefix)}-"
        return httpx.Response(
            206,
            headers={
                "content-range": f"bytes {len(prefix)}-{len(content) - 1}/{len(content)}",
                "content-length": str(len(content) - len(prefix)),
            },
            content=content[len(prefix) :],
            request=request,
        )

    destination = tmp_path / "model.gguf"
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = download_resumable(
            "https://models.example/model.gguf",
            destination,
            expected_size=len(content),
            expected_sha256=digest,
            client=client,
            chunk_size=4,
            retry_backoff_seconds=0,
        )

    assert result.read_bytes() == content
    assert len(requests) == 2
    assert requests[1].headers["range"] == f"bytes={len(prefix)}-"
    assert not destination.with_name("model.gguf.part").exists()


def test_download_resumable_rejects_hash_mismatch_without_publishing(
    tmp_path: Path,
) -> None:
    destination = tmp_path / "model.gguf"
    transport = httpx.MockTransport(
        lambda request: httpx.Response(200, content=b"unverified", request=request)
    )
    with (
        httpx.Client(transport=transport) as client,
        pytest.raises(DownloadError, match="SHA256"),
    ):
        download_resumable(
            "https://models.example/model.gguf",
            destination,
            expected_size=len(b"unverified"),
            expected_sha256="0" * 64,
            client=client,
        )
    assert not destination.exists()
    assert destination.with_name("model.gguf.part").read_bytes() == b"unverified"


def test_download_resumable_keeps_partial_data_when_cancelled(tmp_path: Path) -> None:
    destination = tmp_path / "model.gguf"
    control = DownloadControl()

    def handler(request: httpx.Request) -> httpx.Response:
        control.cancel()
        return httpx.Response(200, content=b"first block", request=request)

    with (
        httpx.Client(transport=httpx.MockTransport(handler)) as client,
        pytest.raises(DownloadCancelled),
    ):
        download_resumable(
            "https://models.example/model.gguf",
            destination,
            expected_size=30,
            expected_sha256="0" * 64,
            client=client,
            control=control,
        )
    assert not destination.exists()


def test_model_import_checks_gguf_header_and_records_exact_hash(tmp_path: Path) -> None:
    source = tmp_path / "import.gguf"
    source.write_bytes(b"GGUF" + b"test payload")
    manager = ModelManager(tmp_path / "data")

    imported = manager.import_gguf("qwen3.5-2b-q4km", source)

    assert imported.installed
    assert imported.path == source.resolve()
    assert imported.sha256 == hashlib.sha256(source.read_bytes()).hexdigest()
    assert manager.list_models()[0].installed


def test_model_import_rejects_non_gguf_file(tmp_path: Path) -> None:
    source = tmp_path / "not-a-model.gguf"
    source.write_bytes(b"not GGUF")
    manager = ModelManager(tmp_path / "data")

    with pytest.raises(ValueError, match="GGUF header"):
        manager.import_gguf("qwen3.5-2b-q4km", source)


def test_recommendation_is_advisory_and_considers_gpu_and_available_memory() -> None:
    limited = HardwareSnapshot(
        "CPU",
        "x64",
        4,
        8,
        16 * 1024**3,
        4 * 1024**3,
        (),
        ("cpu",),
    )
    capable_gpu = HardwareSnapshot(
        "CPU",
        "x64",
        8,
        16,
        32 * 1024**3,
        20 * 1024**3,
        (GPUInfo("GPU", "NVIDIA", 8 * 1024**3, 7 * 1024**3),),
        ("cpu", "cuda"),
    )

    assert recommended_model(limited)[0] == "qwen3.5-2b-q4km"
    assert recommended_model(capable_gpu)[0] == "qwen3.5-4b-q4km"
    assert _asset_names("cpu", "win32", "AMD64") == (
        f"llama-{LLAMA_CPP_RELEASE}-bin-win-cpu-x64.zip",
    )


@pytest.mark.parametrize(
    ("system", "machine", "expected_name"),
    [
        ("win32", "AMD64", f"llama-{LLAMA_CPP_RELEASE}-bin-win-cpu-x64.zip"),
        ("darwin", "arm64", f"llama-{LLAMA_CPP_RELEASE}-bin-macos-arm64.tar.gz"),
        ("linux", "x86_64", f"llama-{LLAMA_CPP_RELEASE}-bin-ubuntu-x64.tar.gz"),
    ],
)
def test_runtime_release_page_fallback_extracts_verified_asset_metadata(
    monkeypatch: pytest.MonkeyPatch,
    system: str,
    machine: str,
    expected_name: str,
) -> None:
    monkeypatch.setattr(sys, "platform", system)
    monkeypatch.setattr(platform, "machine", lambda: machine)
    filename = _asset_names("cpu", system, machine)[0]
    assert filename == expected_name
    digest = "a" * 64

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith(f"/releases/tags/{LLAMA_CPP_RELEASE}"):
            return httpx.Response(403, request=request)
        if request.url.path.endswith(f"/releases/tag/{LLAMA_CPP_RELEASE}"):
            return httpx.Response(
                200,
                text=f"<main>{LLAMA_CPP_RELEASE} {_PINNED_COMMIT[:7]}</main>",
                request=request,
            )
        if request.url.path.endswith(f"/releases/expanded_assets/{LLAMA_CPP_RELEASE}"):
            return httpx.Response(
                200,
                text=(
                    '<ul><li><a href="/ggml-org/llama.cpp/releases/download/'
                    f'{LLAMA_CPP_RELEASE}/{filename}">{filename}</a> SHA256: {digest}</li></ul>'
                ),
                request=request,
            )
        if request.method == "HEAD":
            return httpx.Response(
                200, headers={"content-length": "1234"}, request=request
            )
        return httpx.Response(404, request=request)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        installer = RuntimeInstaller(Path("runtime"), Path("cache"), client=client)
        assets = installer.assets_for_backend("cpu")

    assert assets[0].name == filename
    assert assets[0].size == 1234
    assert assets[0].sha256 == digest


def test_runtime_version_check_accepts_upstream_nightly_build_format(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    server = tmp_path / "llama-server.exe"
    server.write_bytes(b"test")
    monkeypatch.setattr(
        "cleantext_studio.intelligence.runtime.subprocess.run",
        lambda *args, **kwargs: type(
            "Completed", (), {
                "stdout": "",
                "stderr": f"version: 1.1.0-dev (build 12864, commit {_PINNED_COMMIT[:9]})",
            }
        )(),
    )

    _verify_server(server, "b12864")


def test_runtime_version_check_rejects_wrong_nightly_commit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    server = tmp_path / "llama-server.exe"
    server.write_bytes(b"test")
    monkeypatch.setattr(
        "cleantext_studio.intelligence.runtime.subprocess.run",
        lambda *args, **kwargs: type(
            "Completed", (), {
                "stdout": "",
                "stderr": "version: 1.1.0-dev (build 12864, commit deadbee)",
            }
        )(),
    )

    with pytest.raises(RuntimeInstallError, match="different from the pinned build"):
        _verify_server(server, "b12864")


def test_runtime_extraction_rejects_zip_path_traversal(tmp_path: Path) -> None:
    archive = tmp_path / "malicious.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("../outside.txt", "must not escape")

    with pytest.raises(RuntimeInstallError, match="path traversal"):
        _safe_extract(archive, tmp_path / "extract")

    assert not (tmp_path / "outside.txt").exists()
