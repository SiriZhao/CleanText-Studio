# CleanText Studio v3.0.0 candidate gates

Status: `CANDIDATE`. No formal tag or Stable Release has been created.

## Locally verified

| Check | Result |
| --- | --- |
| Web TypeScript typecheck | PASS |
| Web production build | PASS |
| Vitest | PASS, 55 tests across 7 files |
| Release version consistency | PASS, Python, Web, Tauri, Cargo locks, installers, and 12 READMEs |
| Localized README quality | PASS, 12 pages |
| Translation catalogs | PASS, 12 catalogs and 897 base keys |
| Deterministic Prompt Studio evaluation | PASS, 152 of 152 cases |
| Linux and macOS verifier shell syntax | PASS, `bash -n` |
| Release, CI, and desktop-preview workflow YAML | PASS, parsed with the Web dependency `yaml` |
| AI Writing resize browser flow | NOT RUN locally, Playwright process creation returned `spawn EPERM` |
| Full Python suite and coverage | NOT VERIFIED locally, the available Python environments have missing or incompatible compiled dependencies |
| Screenshot quality check | NOT RUN locally, Pillow is absent in system Python and its copied virtual-environment extension cannot import |
| Native installer build and install lifecycle | NOT RUN locally |

The Python collection errors came from the available environment, including an incompatible `pydantic_core` extension, missing `lxml` and Hypothesis extensions, and an unavailable `pytest-cov` in system Python. GitHub Actions must provide the authoritative clean-environment result.

## Required remote gates

- The pull request must pass CI, browser E2E, and the native Windows, macOS ARM64, and Ubuntu 24.04 desktop-preview jobs.
- Windows acceptance must install the release EXE, exercise a custom path and the protected-path recovery fixture, upgrade a SHA-256-verified v2.5.5-r1 payload, launch and smoke the installed app, uninstall, and reinstall.
- macOS acceptance must inspect the installed app and sidecar architectures, run the installed sidecar cleanup smoke, mount and install the DMG, launch and remove the app, preserve the data fixture, and pass the signing and notarization gate.
- Linux acceptance must inspect the DEB and installed x86_64 binaries, run the installed sidecar cleanup smoke, install and launch the package, preserve the data fixture, and remove the package.
- Release workflow execution remains tag-triggered. It creates a draft and publishes Stable only after its platform build, test, provenance, and Web jobs succeed. Create no `v3.0.0` tag until candidate review and the final default-branch gates pass.

## Candidate implementation evidence

- Shared splitter implementation: `web/src/product/ResizableSeparator.tsx`.
- Browser interaction coverage: `web/e2e/workspace.spec.ts`.
- Windows installer recovery: `web/src-tauri/installer.iss` and `web/scripts/verify-installer-relocation-safety.ps1`.
- Linux package acceptance: `web/scripts/verify-linux-deb.sh`.
- macOS package acceptance: `web/scripts/verify-macos-dmg.sh`.
- Native runner workflows: `.github/workflows/unified-desktop-preview.yml` and `.github/workflows/release.yml`.
