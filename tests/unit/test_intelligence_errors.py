from __future__ import annotations

import importlib
import sys
from pathlib import Path
from threading import Event

import pytest

from cleantext_studio.intelligence.downloads import DownloadError
from cleantext_studio.intelligence.model_manager import ModelMetadataError

ROOT = Path(__file__).resolve().parents[2]
SIDECAR = ROOT / "web" / "src-tauri" / "python"


def _intelligence_error():
    if str(SIDECAR) not in sys.path:
        sys.path.insert(0, str(SIDECAR))
    return importlib.import_module("intelligence_api").intelligence_error


@pytest.mark.parametrize(
    "error",
    [
        DownloadError("Model server is unavailable."),
        ModelMetadataError("Could not read model source metadata."),
    ],
)
def test_model_download_errors_have_a_specific_user_facing_code(error: Exception) -> None:
    assert _intelligence_error()(error, Event()) == "download_failed"


def test_cancelled_model_download_keeps_the_cancelled_code() -> None:
    cancelled = Event()
    cancelled.set()

    assert _intelligence_error()(DownloadError("Download cancelled."), cancelled) == "cancelled"
