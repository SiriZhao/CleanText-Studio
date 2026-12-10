from cleantext_studio import update_service
from cleantext_studio.update_service import ReleaseAsset

ASSETS = tuple(
    ReleaseAsset(
        f"CleanText-Studio-v2.5.5-{package}",
        f"https://github.com/SiriZhao/CleanText-Studio/releases/download/v2.5.5-r1/{package}",
    )
    for package in (
        "Windows-x64-Setup.exe",
        "Windows-x64-Portable.zip",
        "macOS-arm64.zip",
        "Linux-x86_64.tar.gz",
        "Windows-x64-SBOM.cdx.json",
    )
)


def test_windows_assets_follow_installation_type(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(update_service.platform, "system", lambda: "Windows")
    monkeypatch.setattr(update_service.platform, "machine", lambda: "AMD64")
    monkeypatch.setattr(update_service.sys, "frozen", True, raising=False)

    installation = tmp_path / "CleanText Studio"
    installation.mkdir()
    monkeypatch.setattr(update_service.sys, "executable", str(installation / "CleanText Studio.exe"))
    assert update_service._asset_for_current_platform(ASSETS) is None
    (installation / "unins000.exe").touch()
    (installation / "unins000.dat").touch()
    assert update_service._asset_for_current_platform(ASSETS) == ASSETS[0]

    portable = tmp_path / "CleanText-Studio-v2.5.5-Windows-x64-Portable" / "CleanText Studio"
    monkeypatch.setattr(update_service.sys, "executable", str(portable / "CleanText Studio.exe"))
    assert update_service._asset_for_current_platform(ASSETS) == ASSETS[1]
    assert update_service._asset_for_current_platform((ASSETS[0], ASSETS[4])) is None


def test_macos_and_linux_match_published_archive_names(monkeypatch) -> None:
    monkeypatch.setattr(update_service.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(update_service.platform, "machine", lambda: "arm64")
    assert update_service._asset_for_current_platform(ASSETS) == ASSETS[2]
    monkeypatch.setattr(update_service.platform, "machine", lambda: "x86_64")
    assert update_service._asset_for_current_platform(ASSETS) is None

    monkeypatch.setattr(update_service.platform, "system", lambda: "Linux")
    assert update_service._asset_for_current_platform(ASSETS) == ASSETS[3]
