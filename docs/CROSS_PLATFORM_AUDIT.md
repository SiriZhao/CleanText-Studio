# CleanText Studio v2.1.0 Cross-Platform Audit

Date: 2026-08-11

This audit records the real Windows/macOS/Linux compatibility work performed
for the existing v2.1.0 release. It does not upgrade the version and does not
claim support for platforms or architectures that were not verified.

| Component | Windows status | macOS status | Linux status | Finding | Resolution |
| --- | --- | --- | --- | --- | --- |
| Platform boundary | Pass | Pass | Pass | Scattered `sys.platform` logic and Windows paths | Added `src/cleantext_studio/platform.py` with platform, resource, config/cache/log, open-path, and shortcut helpers |
| System theme | Pass | Pass | Pass | `winreg` import crashed non-Windows startup | Use Qt `QStyleHints.colorScheme()` first with type-safe winreg fallback |
| Fonts | Pass | Pass | Pass | Linux mono/CJK fallbacks and mac UI fonts were incomplete | Added PingFang, Noto, WenQuanYi, and DejaVu/Menlo/Ubuntu Mono fallback families |
| Resource paths | Pass | Pass | Pass | Development and bundle roots were inferred in multiple places | Centralized `resource_path()` used by app, theme, and About dialog |
| Shortcuts | Pass | Pass | Pass | Hardcoded Ctrl labels/sequences were Windows-oriented | Translate `Ctrl` to Cmd/Meta on macOS; catalogs render platform labels |
| Config directories | Pass | Pass | Pass | Mostly `platformdirs`, but no explicit helper | Added platform config/cache/log/data helpers |
| Credentials | Pass | Pass | Pass | `keyring` backend availability varies by headless environment | Existing session fallback remains; no production key changes |
| Qt Linux runtime | Pass | Pass | Pass | Ubuntu runner lacked `libEGL.so.1` for Qt import | CI installs GL/EGL/XCB/fontconfig runtime libraries before importing Qt |
| Coverage report | Pass | Pass | Pass | Coverage gate assumed Windows backslash paths | `check_package_coverage.py` now normalizes both `/` and `\` |
| PyInstaller spec | Pass | Pass | Pass | Spec was Windows-only | Parameterized EXE options, Windows version info, macOS `.app` BUNDLE, Linux onedir |
| macOS package | Pass | Pass | Pass | No `.app`/icon pipeline | CI generates `.icns` with `sips`/`iconutil` and packages `.app` into `macOS-arm64.zip` |
| Linux package | Pass | Pass | Pass | No Linux artifact | CI builds onedir and packages `Linux-x86_64.tar.gz` with launcher and legal files |
| CI | Pass | Pass | Pass | CI was Windows-only | `ci.yml` and `release.yml` use real Windows/macOS/Linux matrix runners |
| Packaged smoke | Pass | Pass | Pass | Windows-only packaged smoke | Windows, macOS app executable, and Linux executable are launched and verified |
| README/Release | Pass | Pass | Pass | READMEs said Windows x64 only | Synced all 12 READMEs with platform facts, badges, and release filenames; Release Notes updated |

## Verified runners

- Windows: `windows-latest`, Python 3.12, x86_64
- macOS: `macos-14`, Python 3.12, Apple Silicon arm64
- Linux: `ubuntu-latest`, Python 3.12, x86_64

Each runner ran dependency install, Ruff, mypy, translation checks, UI
language consistency, user-visible string audit, dependency audit, screenshot
and showcase checks, cleaning freeze, full pytest with coverage, package
coverage gates, DOCX structure verification, secret scan, package build, and
packaged application smoke.

## Known limits

- macOS package is unsigned and not notarized.
- macOS Intel x86_64 was not built because the verified runner is Apple
  Silicon.
- Linux package is a standalone tar.gz, not an AppImage or `.deb`.
- Bit-for-bit reproducible PyInstaller/Inno Setup builds remain out of scope.
