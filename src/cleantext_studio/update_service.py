"""Read-only GitHub Release checks for the desktop application."""

from __future__ import annotations

import json
import platform
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from pathlib import Path
from typing import Any

import httpx
from PySide6.QtCore import QSettings

from cleantext_studio.versioning import AppVersion

REPOSITORY = "SiriZhao/CleanText-Studio"
RELEASE_API = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
RELEASE_LIST_API = f"https://api.github.com/repos/{REPOSITORY}/releases?per_page=50"
RELEASES_PAGE = f"https://github.com/{REPOSITORY}/releases/latest"
_CACHE_TTL = timedelta(hours=24)
_REQUEST_TIMEOUT = 8.0


class UpdateStatus(StrEnum):
    AVAILABLE = "available"
    LATEST = "latest"
    SKIPPED = "skipped"
    SNOOZED = "snoozed"
    OFFLINE = "offline"
    RATE_LIMITED = "rate_limited"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass(frozen=True, slots=True)
class ReleaseAsset:
    name: str
    url: str


@dataclass(frozen=True, slots=True)
class ReleaseInfo:
    version: str
    published_at: str
    notes: str
    url: str
    prerelease: bool
    assets: tuple[ReleaseAsset, ...]


@dataclass(frozen=True, slots=True)
class UpdateResult:
    status: UpdateStatus
    current_version: str
    release: ReleaseInfo | None = None
    recommended_asset: ReleaseAsset | None = None
    checksum_asset: ReleaseAsset | None = None
    detail: str = ""


def _parse_release(value: dict[str, Any]) -> ReleaseInfo:
    tag = str(value.get("tag_name", ""))
    AppVersion.parse(tag)
    url = str(value.get("html_url", ""))
    if not url.startswith(f"https://github.com/{REPOSITORY}/releases/"):
        raise ValueError("Release page is outside the official repository")
    assets: list[ReleaseAsset] = []
    for raw_asset in value.get("assets", []):
        if not isinstance(raw_asset, dict):
            continue
        name = str(raw_asset.get("name", ""))
        download = str(raw_asset.get("browser_download_url", ""))
        if name and download.startswith(f"https://github.com/{REPOSITORY}/releases/download/"):
            assets.append(ReleaseAsset(name, download))
    return ReleaseInfo(
        version=tag,
        published_at=str(value.get("published_at", "")),
        notes=str(value.get("body", "")),
        url=url,
        prerelease=bool(value.get("prerelease", False)),
        assets=tuple(assets),
    )


def _asset_for_current_platform(assets: tuple[ReleaseAsset, ...]) -> ReleaseAsset | None:
    system = platform.system().casefold()
    machine = platform.machine().casefold()
    if system == "windows" and machine in {"amd64", "x86_64"}:
        if not getattr(sys, "frozen", False):
            return None
        folder = Path(sys.executable).parent
        if any(uninstaller.with_suffix(".dat").is_file() for uninstaller in folder.glob("unins*.exe")):
            package = "windows-x64-setup.exe"
        elif any(
            part.casefold() == "portable"
            or re.fullmatch(r"cleantext-studio-v[0-9][0-9a-z.-]*-windows-x64-portable", part.casefold())
            for part in folder.parts
        ):
            package = "windows-x64-portable.zip"
        else:
            return None
    elif system == "darwin" and machine in {"arm64", "aarch64"}:
        package = "macos-arm64.zip"
    elif system == "linux" and machine in {"x86_64", "amd64"}:
        package = "linux-x86_64.tar.gz"
    else:
        return None
    release_name = re.compile(r"cleantext-studio-v[0-9][0-9a-z.-]*-" + re.escape(package))
    return next((asset for asset in assets if release_name.fullmatch(asset.name.casefold())), None)


def _cached_release(settings: QSettings, channel: str) -> ReleaseInfo | None:
    raw = settings.value(f"updates/cache/{channel}", "")
    if not raw:
        return None
    try:
        value = json.loads(str(raw))
        if isinstance(value, dict):
            return _parse_release(value)
    except (ValueError, TypeError, json.JSONDecodeError):
        pass
    return None


def _release_to_json(release: ReleaseInfo) -> str:
    return json.dumps(
        {
            "tag_name": release.version,
            "published_at": release.published_at,
            "body": release.notes,
            "html_url": release.url,
            "prerelease": release.prerelease,
            "assets": [
                {"name": asset.name, "browser_download_url": asset.url}
                for asset in release.assets
            ],
        },
        ensure_ascii=False,
    )


class UpdateService:
    """Checks official release metadata and stores only update preferences."""

    def __init__(
        self,
        settings: QSettings,
        current_version: str,
        *,
        transport: httpx.BaseTransport | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        self.settings = settings
        self.current_version = current_version
        self.transport = transport
        self.now = now or (lambda: datetime.now(UTC))
        AppVersion.parse(current_version)

    def check(
        self,
        *,
        force: bool = False,
        include_prerelease: bool = False,
        cancelled: Callable[[], bool] | None = None,
    ) -> UpdateResult:
        channel = "beta" if include_prerelease else "stable"
        cached = _cached_release(self.settings, channel)
        if cancelled and cancelled():
            return UpdateResult(UpdateStatus.CANCELLED, self.current_version)
        if not force and cached is not None and self._is_recent("updates/lastSuccess", _CACHE_TTL):
            return self._compare(cached)
        if not force and self._backoff_active():
            return UpdateResult(UpdateStatus.FAILED, self.current_version, detail="backoff")

        endpoint = RELEASE_LIST_API if include_prerelease else RELEASE_API
        headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
        etag = str(self.settings.value(f"updates/etag/{channel}", ""))
        if etag:
            headers["If-None-Match"] = etag
        try:
            with httpx.Client(timeout=_REQUEST_TIMEOUT, transport=self.transport) as client:
                response = client.get(endpoint, headers=headers)
            if cancelled and cancelled():
                return UpdateResult(UpdateStatus.CANCELLED, self.current_version)
            if response.status_code == 304 and cached is not None:
                release = cached
            elif response.status_code == 403 and (
                response.headers.get("x-ratelimit-remaining") == "0"
                or "rate limit" in response.text.casefold()
            ):
                self._record_failure()
                return UpdateResult(UpdateStatus.RATE_LIMITED, self.current_version)
            else:
                response.raise_for_status()
                payload = response.json()
                release = self._select_release(payload, include_prerelease)
                self.settings.setValue(f"updates/cache/{channel}", _release_to_json(release))
                if response.headers.get("etag"):
                    self.settings.setValue(f"updates/etag/{channel}", response.headers["etag"])
            self.settings.setValue("updates/lastSuccess", self.now().isoformat())
            self.settings.setValue("updates/failureCount", 0)
            self.settings.remove("updates/nextRetry")
            self.settings.sync()
            return self._compare(release)
        except (httpx.TimeoutException, httpx.ConnectError, httpx.NetworkError):
            self._record_failure()
            return UpdateResult(UpdateStatus.OFFLINE, self.current_version)
        except (httpx.HTTPStatusError, httpx.InvalidURL, ValueError, TypeError, KeyError) as exc:
            self._record_failure()
            return UpdateResult(UpdateStatus.FAILED, self.current_version, detail=str(exc))

    def skip(self, release: ReleaseInfo) -> None:
        self.settings.setValue("updates/skippedVersion", release.version)
        self.settings.sync()

    def remind_later(self, release: ReleaseInfo) -> None:
        self.settings.setValue("updates/snoozedVersion", release.version)
        self.settings.setValue("updates/snoozedUntil", (self.now() + timedelta(hours=24)).isoformat())
        self.settings.sync()

    def _select_release(self, payload: Any, include_prerelease: bool) -> ReleaseInfo:
        if not include_prerelease:
            if not isinstance(payload, dict):
                raise ValueError("Invalid GitHub release response")
            release = _parse_release(payload)
            if release.prerelease:
                raise ValueError("Stable channel returned a prerelease")
            return release
        if not isinstance(payload, list):
            raise ValueError("Invalid GitHub release list")
        releases = [
            _parse_release(item)
            for item in payload
            if isinstance(item, dict) and not item.get("draft")
        ]
        applicable = [release for release in releases if release.prerelease]
        if not applicable:
            applicable = [release for release in releases if not release.prerelease]
        if not applicable:
            raise ValueError("No published releases were found")
        return max(applicable, key=lambda item: AppVersion.parse(item.version))

    def _compare(self, release: ReleaseInfo) -> UpdateResult:
        if AppVersion.parse(release.version) <= AppVersion.parse(self.current_version):
            return UpdateResult(UpdateStatus.LATEST, self.current_version, release)
        if str(self.settings.value("updates/skippedVersion", "")) == release.version:
            status = UpdateStatus.SKIPPED
        elif (
            str(self.settings.value("updates/snoozedVersion", "")) == release.version
            and self._is_in_future(str(self.settings.value("updates/snoozedUntil", "")))
        ):
            status = UpdateStatus.SNOOZED
        else:
            status = UpdateStatus.AVAILABLE
        checksum = next(
            (asset for asset in release.assets if asset.name.casefold() in {"sha256sums", "sha256sums.txt"}),
            None,
        )
        return UpdateResult(
            status,
            self.current_version,
            release,
            _asset_for_current_platform(release.assets),
            checksum,
        )

    def _is_recent(self, key: str, ttl: timedelta) -> bool:
        age = self._age(key)
        return age is not None and age < ttl

    def _backoff_active(self) -> bool:
        return self._is_in_future(str(self.settings.value("updates/nextRetry", "")))

    def _age(self, key: str) -> timedelta | None:
        try:
            timestamp = datetime.fromisoformat(str(self.settings.value(key, "")))
            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(tzinfo=UTC)
            return self.now() - timestamp
        except ValueError:
            return None

    def _is_in_future(self, value: str) -> bool:
        try:
            timestamp = datetime.fromisoformat(value)
            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(tzinfo=UTC)
            return timestamp > self.now()
        except ValueError:
            return False

    def _record_failure(self) -> None:
        raw = self.settings.value("updates/failureCount", 0)
        count = max(0, int(raw)) + 1 if isinstance(raw, (int, str)) and str(raw).isdigit() else 1
        delay_minutes = min(15 * (2 ** min(count - 1, 5)), 12 * 60)
        self.settings.setValue("updates/failureCount", count)
        self.settings.setValue("updates/nextRetry", (self.now() + timedelta(minutes=delay_minutes)).isoformat())
        self.settings.sync()
