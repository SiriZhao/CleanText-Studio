# CleanText Studio v2.5.0 Release Report

**Release date:** 2026-11-29  
**Status:** Released

## Publication

- Release: https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.0
- GitHub Pages: https://sirizhao.github.io/CleanText-Studio/
- Release commit: `7198c07093270aa60e633a36cc94e29f2b5b0665`
- Annotated tag: `v2.5.0` (tag object `392fbbef726ab8f2ac5f52d31f98c1959d87bd62`)
- Release workflow: https://github.com/SiriZhao/CleanText-Studio/actions/runs/46225144054

The formal, non-prerelease release contains a Windows x64 installer and
portable ZIP, macOS arm64 ZIP, Linux x86_64 tarball, and static Web ZIP.
Platform build manifests, CycloneDX SBOMs, `SHA256SUMS.txt`, and release notes
are attached. GitHub Pages is configured from `main/docs`; the published site
was checked and returned HTTP 200.

## Release Gates

All required release and pull-request checks passed:

- `pip-audit -r requirements.lock` and the Web production dependency audit.
- Python lint, type checks, translation checks, and the test suite with the
  configured coverage threshold.
- Web unit tests and Playwright end-to-end tests on Chromium, Firefox, and
  WebKit.
- Windows, macOS arm64, and Linux x86_64 package builds; packaged Windows
  application verification; release provenance and asset validation.
- Required GitHub Actions `test` status check.

Release workflow run `46225144054` completed successfully, including all five
jobs: Windows, macOS-arm64, Linux, Web browser workspace, and Publish release
assets. The CI run for PR #12 (`46224627721`) also completed successfully.

The release generates dependency SBOMs and runtime license inventories. The
release workflow excludes GPL-only Qt modules from distributed runtime
packages; the dependency and packaging checks passed.

## Changes and Scope

Release blockers fixed during final verification included annotated-tag
restoration and validation across builds, using Bash for version checks on
Windows, adding the required `test` gate, and ignoring generated root-level
JUnit output while keeping source-provenance validation strict.

Desktop and Web UI redesign remains out of scope and is deferred to v2.5.5.

## Known Distribution Limitations

- The Windows installer is unsigned.
- The macOS build is unsigned and not notarized because no Apple Developer
  signing certificate was configured.
- The browser workspace does not convert legacy binary `.doc` files; that
  workflow requires the desktop application and a local LibreOffice install.
