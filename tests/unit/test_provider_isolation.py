"""Provider identity and SDK-independent keyring boundaries. Never open a user's keychain."""

from __future__ import annotations

import importlib
import json
from pathlib import Path
from threading import Event

import keyring.core
import pytest
from keyring.backends.fail import Keyring
from pydantic import ValidationError

from cleantext_studio.llm.models import ProviderConfig

SIDECAR = Path(__file__).resolve().parents[2] / "web" / "src-tauri" / "python"
PROFILE = {
    "name": "lab",
    "base_url": "https://first.example/v1",
    "provider_type": "openai",
    "model": "a",
}


@pytest.mark.parametrize(
    "url",
    [
        "http://localhost.invalid/v1",
        "http://127.0.0.1.example",
        "http://localhost@other.example",
        "https://user:pass@other.example",
        "https://example.org/v1?token=unsafe",
        "https://example.org/#fragment",
        "https://host:99999",
        "https://",
        "https://a\\b",
        "https://exam\tple.org",
    ],
)
def test_provider_storage_cannot_bypass_endpoint_policy(url: str) -> None:
    with pytest.raises(ValidationError):
        ProviderConfig.model_validate({**PROFILE, "base_url": url})


@pytest.mark.parametrize(
    "url", ["http://localhost:8080", "http://127.0.0.1/v1", "http://[::1]:4000/v1"]
)
def test_exact_loopback_still_works(url: str) -> None:
    assert ProviderConfig.model_validate({**PROFILE, "base_url": url + "/"}).base_url == url


def test_provider_edits_never_rebind_a_legacy_or_session_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The official unavailable-keychain backend raises NoKeyringError on all operations.
    monkeypatch.setattr(keyring.core, "_keyring_backend", Keyring())
    monkeypatch.syspath_prepend(str(SIDECAR))
    api = importlib.import_module("intelligence_api")
    service = api.IntelligenceService(data=tmp_path / "data", config=tmp_path / "configuration")

    def save(config: dict[str, str], secret: str = "") -> dict:
        return service.handle(
            "intelligence.providerSave",
            {"config": config, "secret": secret},
            Event(),
            lambda _: None,
        )

    try:
        path = service.providers.path
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(json.dumps({"schema_version": 1, "providers": [PROFILE]}), encoding="utf-8")
        service.credentials.save("lab", "legacy-fixture", persistent=False)
        save({**PROFILE, "model": "b"})
        existing = service.providers.load()[0]
        assert existing.model == "b"
        assert service.credentials.get(existing.credential_name) == "legacy-fixture"
        original_metadata = path.read_bytes()
        for changes in (
            {"provider_type": "gemini"},
            {"base_url": "https://second.example/v1"},
            {"base_url": "https://first.example/v2"},
        ):
            with pytest.raises(api.IntelligenceError, match="credential_missing"):
                save({**PROFILE, **changes}, "  ")
            assert path.read_bytes() == original_metadata

        changed = {**PROFILE, "base_url": "https://second.example/v1"}
        assert save(changed, "replacement-fixture") == {"persistent": False}
        updated = service.providers.load()[0]
        assert updated.credential_name != existing.credential_name
        assert service.credentials.get(updated.credential_name) == "replacement-fixture"
        assert "fixture" not in path.read_text(encoding="utf-8")
        assert (
            "credential_scope"
            not in service.handle("intelligence.providers", {}, Event(), lambda _: None)[0]
        )
        save({**changed, "model": "c"})
        assert service.providers.load()[0].credential_name == updated.credential_name
        service.credentials.clear_session()
        with pytest.raises(api.IntelligenceError, match="credential_missing"):
            service._provider("provider:lab")
    finally:
        service.close()


def test_endpoint_account_is_unambiguous_and_does_not_depend_on_model() -> None:
    base = {**PROFILE, "credential_scope": "endpoint"}
    account = ProviderConfig.model_validate(base).credential_name
    assert len(account) > 80
    assert ProviderConfig.model_validate({**base, "model": "b"}).credential_name == account
    for edit in (
        {"name": "other"},
        {"provider_type": "gemini"},
        {"base_url": "https://other.example"},
    ):
        assert ProviderConfig.model_validate({**base, **edit}).credential_name != account
