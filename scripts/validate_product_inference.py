"""Exercise the native intelligence service against locally cached, pinned GGUFs."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from threading import Event
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "web" / "src-tauri" / "python"))


def main() -> int:
    from intelligence_api import IntelligenceService

    from cleantext_studio.llm.models import ProviderConfig, ProviderType

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="Existing model and runtime cache; accessed read-only")
    parser.add_argument("scratch", type=Path, help="Fresh directory for the isolated profile and evidence")
    args = parser.parse_args()
    if args.scratch.resolve().is_relative_to(args.cache.resolve()):
        parser.error("The test profile must be separate from the source cache.")
    args.scratch.mkdir(parents=True, exist_ok=True)
    data = args.scratch / "data"
    config = args.scratch / "config"
    config.mkdir(exist_ok=True)
    (config / "intelligence-ui.json").write_text('{"network": false}', encoding="utf-8")
    shutil.copytree(args.cache / "runtime", data / "runtime", ignore=shutil.ignore_patterns("cuda", "vulkan"), dirs_exist_ok=True)
    for source in (args.cache / "models").rglob("*"):
        if source.is_file() and source.suffix in {".gguf", ".json"}:
            target = data / "models" / source.relative_to(args.cache / "models")
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.is_file() and target.stat().st_size == source.stat().st_size:
                continue
            if source.suffix == ".gguf":
                try:
                    os.link(source, target)
                except OSError:
                    shutil.copyfile(source, target)
            else:
                shutil.copy2(source, target)
    service = IntelligenceService(data, config)
    evidence = []
    try:
        for index, model in enumerate(service.catalog()["models"]):
            model_id = model["id"]
            signal = Event()
            events: list[dict] = []
            payload = {"modelId": model_id}
            started = perf_counter()
            service.handle("intelligence.verify", payload, signal, events.append)
            verified_at = perf_counter()
            loaded = service.handle("intelligence.load", payload, signal, events.append)
            loaded_at = perf_counter()
            request = {
                **payload,
                "system": "Correct the English grammar. Provide only the corrected sentence.",
                "text": "The team are ready and it have checked all four samples.",
                "temperature": 0,
                "maxTokens": 128,
            }
            result = service.handle("intelligence.generate", request, signal, events.append)
            assert result["text"].strip() and any(item["event"] == "delta" for item in events)
            tokens = service.handle("intelligence.tokenize", {**payload, "texts": [request["text"], result["text"]]},
                                    signal, events.append)
            assert all(count > 0 for count in tokens["counts"])
            entry = {
                "id": model_id, "bytes": model["sizeBytes"], "runtime": loaded["runtime"],
                "verification_ms": round((verified_at - started) * 1000, 2),
                "startup_ms": round((loaded_at - verified_at) * 1000, 2),
                "generation_ms": round((perf_counter() - loaded_at) * 1000, 2),
                "stream_delta_count": sum(item["event"] == "delta" for item in events), "result": result,
                "raw_tokenizer_counts": tokens["counts"],
                "network_enabled": service.catalog()["network"],
            }
            if index == 0:
                cancellation = Event()

                def cancel_on_delta(event: dict, control: Event = cancellation) -> None:
                    if event.get("event") == "delta":
                        control.set()

                try:
                    service.handle("intelligence.generate", {**request, "system": "Write a long list of practical editing tips.",
                        "maxTokens": 300}, cancellation, cancel_on_delta)
                except Exception as exc:
                    from intelligence_api import intelligence_error
                    entry["stream_cancellation"] = intelligence_error(exc, cancellation)
                else:
                    raise AssertionError("Generation completed despite requesting cancellation.")
                assert entry["stream_cancellation"] == "cancelled"

                endpoint = service.local.runtime.endpoint
                credential = service.local.runtime.session_api_key
                assert endpoint and credential
                configuration = ProviderConfig(
                    name="isolated-openai-compatible", provider_type=ProviderType.OPENAI_COMPATIBLE,
                    base_url=endpoint, model=result["modelId"], max_output_tokens=128, temperature=0,
                )
                service.handle("intelligence.network", {"enabled": True}, Event(), events.append)
                service.providers.save([configuration])
                service.credentials.save(configuration.name, credential, persistent=False)
                try:
                    listed = service.handle("intelligence.providerTest",
                                            {"modelId": "provider:" + configuration.name}, Event(), events.append)
                    compatible = service.handle("intelligence.generate", {**request,
                        "modelId": "provider:" + configuration.name}, Event(), events.append)
                    assert listed["models"] and compatible["text"].strip()
                    entry["loopback_compatible_provider"] = {
                        "models_count": len(listed["models"]), "result": compatible["text"], "usage": compatible.get("usage"),
                    }
                finally:
                    service.providers.save([])
                    service.credentials.clear_session()
                    service.handle("intelligence.network", {"enabled": False}, Event(), events.append)
            evidence.append(entry)
            (args.scratch / "inference.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
            service.handle("intelligence.unload", payload, Event(), lambda _event: None)
    finally:
        service.close()
    print(f"Validated {len(evidence)} local models with networking disabled.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
