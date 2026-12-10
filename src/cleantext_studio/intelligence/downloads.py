from __future__ import annotations

import hashlib
import os
import re
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import httpx


class DownloadError(RuntimeError):
    pass


class DownloadCancelled(DownloadError):
    pass


class DownloadPaused(DownloadError):
    pass


@dataclass(slots=True, frozen=True)
class DownloadProgress:
    received_bytes: int
    total_bytes: int
    bytes_per_second: float
    resumed: bool

    @property
    def fraction(self) -> float:
        return min(1.0, self.received_bytes / self.total_bytes) if self.total_bytes else 0.0


class DownloadControl:
    """Thread-safe pause, resume and cancel controls shared with a UI worker."""

    def __init__(self) -> None:
        self._cancelled = threading.Event()
        self._paused = threading.Event()
        self._external_cancel: threading.Event | None = None

    @property
    def cancelled(self) -> bool:
        return self._cancelled.is_set() or (
            self._external_cancel is not None and self._external_cancel.is_set()
        )

    def bind_cancellation(self, event: threading.Event) -> None:
        self._external_cancel = event

    @property
    def paused(self) -> bool:
        return self._paused.is_set()

    def cancel(self) -> None:
        self._cancelled.set()

    def pause(self) -> None:
        self._paused.set()

    def resume(self) -> None:
        self._paused.clear()


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(chunk_size), b""):
            digest.update(block)
    return digest.hexdigest()


def download_resumable(
    url: str,
    destination: Path,
    *,
    expected_size: int,
    expected_sha256: str,
    client: httpx.Client | None = None,
    control: DownloadControl | None = None,
    progress: Callable[[DownloadProgress], None] | None = None,
    chunk_size: int = 1024 * 1024,
    max_retries: int = 3,
    retry_backoff_seconds: float = 1.0,
) -> Path:
    """Download to a resumable sidecar, verify size and SHA256, then publish atomically."""
    if expected_size <= 0 or len(expected_sha256) != 64:
        raise ValueError("Expected download size and SHA256 are required.")
    if max_retries < 0 or retry_backoff_seconds < 0:
        raise ValueError("Retry count and backoff must be non-negative.")
    if any(char not in "0123456789abcdefABCDEF" for char in expected_sha256):
        raise ValueError("Expected SHA256 is not hexadecimal.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(destination.name + ".part")
    own_client = client is None
    active_client = client or httpx.Client(
        follow_redirects=True,
        timeout=httpx.Timeout(connect=20, read=60, write=60, pool=20),
        headers={"User-Agent": "CleanText-Studio/3.0.0"},
    )
    active_control = control or DownloadControl()
    start_time = time.monotonic()
    starting_bytes = partial.stat().st_size if partial.exists() else 0
    consecutive_failures = 0
    if starting_bytes > expected_size:
        raise DownloadError("Partial download is larger than the verified remote file.")
    try:
        while True:
            if active_control.cancelled:
                raise DownloadCancelled("Download cancelled; partial data was kept for resume.")
            if active_control.paused:
                time.sleep(0.1)
                continue
            offset = partial.stat().st_size if partial.exists() else 0
            if offset == expected_size:
                break
            headers = {"Range": f"bytes={offset}-"} if offset else {}
            restart = False
            try:
                with active_client.stream("GET", url, headers=headers) as response:
                    if response.status_code not in {200, 206}:
                        raise DownloadError(f"Model server returned HTTP {response.status_code}.")
                    if response.status_code == 206:
                        content_range = response.headers.get("content-range", "")
                        range_match = re.fullmatch(
                            r"bytes (\d+)-(\d+)/(\d+)", content_range, re.IGNORECASE
                        )
                        if (
                            not range_match
                            or int(range_match.group(1)) != offset
                            or int(range_match.group(2)) < offset
                            or int(range_match.group(3)) != expected_size
                        ):
                            raise DownloadError(
                                "Model server returned an invalid byte range for resume."
                            )
                        expected_range_bytes = (
                            int(range_match.group(2)) - int(range_match.group(1)) + 1
                        )
                        content_length = response.headers.get("content-length")
                        if content_length and int(content_length) != expected_range_bytes:
                            raise DownloadError(
                                "Model server byte-range length does not match its headers."
                            )
                    append = offset > 0 and response.status_code == 206
                    if offset > 0 and response.status_code == 200:
                        offset = 0
                    mode = "ab" if append else "wb"
                    with partial.open(mode) as stream:
                        for block in response.iter_bytes(chunk_size=chunk_size):
                            if active_control.cancelled:
                                raise DownloadCancelled(
                                    "Download cancelled; partial data was kept for resume."
                                )
                            if active_control.paused:
                                restart = True
                                break
                            if not block:
                                continue
                            stream.write(block)
                            current = stream.tell()
                            if current > expected_size:
                                raise DownloadError("Downloaded more bytes than the verified file size.")
                            if progress:
                                elapsed = max(time.monotonic() - start_time, 0.001)
                                progress(
                                    DownloadProgress(
                                        current,
                                        expected_size,
                                        (current - starting_bytes) / elapsed,
                                        starting_bytes > 0,
                                    )
                                )
                        stream.flush()
                        os.fsync(stream.fileno())
                consecutive_failures = 0
                if restart:
                    continue
            except DownloadError:
                raise
            except httpx.HTTPError as exc:
                if active_control.cancelled:
                    raise DownloadCancelled(
                        "Download cancelled; partial data was kept for resume."
                    ) from exc
                consecutive_failures += 1
                if consecutive_failures > max_retries:
                    raise DownloadError(
                        "Model download failed after resumable retries; "
                        f"partial data can be resumed: {exc}"
                    ) from exc
                if progress:
                    progress(
                        DownloadProgress(
                            partial.stat().st_size if partial.exists() else 0,
                            expected_size,
                            0,
                            starting_bytes > 0,
                        )
                    )
                time.sleep(retry_backoff_seconds * min(consecutive_failures, 4))
                continue
        if active_control.cancelled:
            raise DownloadCancelled("Download cancelled; partial data was kept for resume.")
        if partial.stat().st_size != expected_size:
            raise DownloadError(
                f"Model size check failed: expected {expected_size} bytes, "
                f"received {partial.stat().st_size}."
            )
        actual = sha256_file(partial)
        if actual.lower() != expected_sha256.lower():
            raise DownloadError("Model SHA256 verification failed.")
        os.replace(partial, destination)
        if progress:
            progress(
                DownloadProgress(
                    expected_size,
                    expected_size,
                    (expected_size - starting_bytes) / max(time.monotonic() - start_time, 0.001),
                    starting_bytes > 0,
                )
            )
        return destination
    finally:
        if own_client:
            active_client.close()
