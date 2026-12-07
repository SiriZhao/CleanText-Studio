# CleanText Studio v3.0.0-rc.1 release readiness

Review date: 2026-12-07

> Latest validation evidence is recorded in reports/evidence/v3-rc1-validation-20261207-r33/. The current no-bundle diagnostic executable is SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc.

## Decision

**RC1 BLOCKED.** The current no-bundle diagnostic executable is SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc, 15,536,640 bytes, with product version 3.0.0-rc.1. Web production build, 55 Web unit tests, 493 Python non-GUI tests at 91.38% coverage, Chromium 19/19, and the targeted native no-AI task flow pass at their recorded scope. Native clipboard copy and paste remain PARTIAL, current-binary AI inference is not verified, and the formal AppId install lifecycle is blocked. No installer was built for the formal AppId.

## Release gates

| Gate | Status | Evidence |
|---|---|---|
| Version identity | **PASS** | `web/package.json`, `web/src-tauri/tauri.conf.json`, and Cargo metadata identify `3.0.0-rc.1`. The native executable reports file/product version `3.0.0-rc.1` with numeric PE tuple `3.0.0.0`. The Inno Setup executable uses `3.0.0.1` as its numeric file-version tuple. |
| Current Windows x64 native build | **PASS, NO-BUNDLE DIAGNOSTIC BUILD** | The Release executable is 15,536,640 bytes, version 3.0.0-rc.1, SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc. It was built with --no-bundle and has no installer acceptance. |
| Web production assets | **PASS** | The desktop and Chromium production builds passed TypeScript checking. The largest emitted JavaScript chunk was 440.79 kB. |
| Web unit suite | **PASS** | `npm test` completed with 55 tests passing across 7 files. |
| Python cleaner, document, and math suite | **PASS** | 493 non-GUI tests passed with 91.38% combined cleaner, document, and math coverage using the worktree .venv. |
| Rust formatting and unit suite | **PASS, RELEASE PROFILE** | `cargo fmt --manifest-path web/src-tauri/Cargo.toml -- --check` passed. `cargo test --manifest-path web/src-tauri/Cargo.toml --locked --release` passed all 5 tests. The debug-profile attempt stalled during Tauri dependency compilation under the read-only Cargo cache. |
| Chromium browser E2E | **PASS, 19/19** | Chrome 158.0.8127.108 with the single-process Vite and Playwright runner completed all 19 cases with exit code 0. Result record: reports/evidence/v3-rc1-validation-20261207-r33/chromium-e2e-result.json. |
| Current native cleaning and startup | **PASS, TARGETED, HASH LINKED** | The r33 isolated WebView2 run used the executable SHA above. Startup was 964 ms. Structured sample cleanup/render took 2,327 ms and produced a table plus three rendered math blocks. These are single observations, and no model was loaded. |
| Python GUI suite process | **PARTIAL** | The latest .venv --no-cov rerun emitted 40 pass markers, then exited with Windows code -1073740791 before printing the pytest summary. The log is reports/evidence/v3-rc1-validation-20261207-r33/python-gui-no-cov.log. Earlier isolated module runs passed all 40 assertions. |
| Current native WebView2 task flows | **PARTIAL, CURRENT EXECUTABLE** | Structured cleanup, AI Writing pointer and keyboard divider resizing with draft retention, and Prompt Studio preview, save, and reopen passed. Copy and Paste failed. The UI displayed the corrected localized failure message, with no page or console errors. Evidence is in `reports/evidence/v3-rc1-validation-20261207-r33/native-non-ai/`. |
| Offline local inference | **PASS, TARGETED** | Qwen 3.5 2B and 4B CPU inference, streaming, cancellation, tokenization, and network-disabled checks completed. This does not establish every model, hardware backend, or first-time download path. |
| Current native AI task flows | **NOT VERIFIED ON CURRENT BINARY** | The current hash-linked benchmark ran without a model. A fresh model download previously returned a network failure. Qwen 3.5 2B/4B inference results belong to earlier executables and remain historical. |
| Native Windows clipboard integration | **PARTIAL** | The serial r33 Tauri write call failed, the system clipboard remained unavailable, and the UI displayed `Clipboard access failed. Try again.`. A separate clipboard preflight also returned a Windows `ExternalException`. The write/read round trip is not accepted. |
| UI and first-use acceptance | **PASS, TARGETED CHROMIUM; PARTIAL OVERALL** | The 19-case browser suite covers AI Writing divider interaction and draft retention, Prompt Studio persistence, text cleanup, conversion/export, locale switching, RTL, themes, and responsive layouts. Native AI inference, complete accessibility and display-scale coverage, and independent first-use study remain open. |
| Current diagnostic installer package | **PASS, DIAGNOSTIC ONLY** | Inno Setup 6.7.3 compiled the current payload with test AppId DDA1A9E4-3B5B-4303-8DC0-5EEA0B277392. Setup SHA-256 d609f549776d329d847736e7263a3167cf0e48a0127bf6195daa0c03f92a3dc0. It was not installed and is not an official candidate. |
| Formal AppId installer and lifecycle | **BLOCKED, NO VM AVAILABLE** | The formal AppId is `{A8A01C8C-7B35-4F18-9C14-72CAEE75A811}`. The user confirmed no VM is available. Fresh install, upgrade, protected-directory/admin, rollback, retention, uninstall, and reinstall remain untested. The existing host installation was left untouched. |
| Official RC1 package, checksum manifest, and release notes | **WITHHELD** | Release gates have not passed. There is no accepted package in `dist/`, no official `SHA256SUMS.txt`, and no RC1 release note presented as verified. An earlier RC1-named setup under `.tmp` was relabelled as unverified diagnostic evidence because its AppId and payload provenance could not be established. |
| Signing | **NOT AVAILABLE** | The current native executable and diagnostic setup are unsigned. No trusted signing identity was available. |
| Remote publication | **NOT PERFORMED** | No push, tag, or remote release was created. |

## Implementation and evidence

The working branch is `codex/v3.0.0-product-experience` at HEAD `35ac288e037f76d446a0372d8d6b6a449b771707`. This worktree contains pre-existing staged and unstaged changes. The r33 executable was built from that dirty worktree, so its recorded hash is the payload identity and does not represent a clean commit build.

- AI Writing and Prompt Studio interaction evidence is indexed in [`V3_RC1_UI_UX_ACCEPTANCE.md`](V3_RC1_UI_UX_ACCEPTANCE.md) and `reports/screenshots/v3-rc1/`.
- Source and native GUI timing data is indexed in V3_RC1_PERFORMANCE_REPORT.md, reports/evidence/v3-rc1-performance/, and reports/evidence/v3-rc1-validation-20261207-r33/.
- Individual test outcomes and the incomplete GUI and runner checks are listed in [`V3_RC1_TEST_MATRIX.md`](V3_RC1_TEST_MATRIX.md).
- The current r33 diagnostic package identity, setup hash, and compiler output are recorded in reports/evidence/v3-rc1-validation-20261207-r33/installer/. The installer is unsigned, was not installed, and uses a diagnostic AppId.
- The earlier preview.4 special-folder failure and this RC1 follow-up are recorded in [`WINDOWS_INSTALLER_PREVIEW4_ACCEPTANCE.md`](WINDOWS_INSTALLER_PREVIEW4_ACCEPTANCE.md).

## Remaining acceptance work

1. Obtain access to an isolated Windows VM/Sandbox administrator session, which is not available in this run, then exercise formal-AppId fresh install, v2.5.5 upgrade, custom/protected directories, elevation choice, cancellation/rollback, shortcut, launch, Prompt Studio IndexedDB/model retention, uninstall, and reinstall.
2. Run current-binary AI Writing and Prompt Studio flows with a verified local model, including generation, streaming, cancellation, and attachment optimization. Current-binary inference remains unverified.
3. Diagnose the Python GUI process exit -1073740791 after 40 pass markers, then finish native high-DPI, minimum-window, keyboard, accessibility, modal recovery, and non-Chromium browser checks.
4. After every gate passes, build the formal-AppId installer from the hash-verified executable, rerun key lifecycle flows on that package, generate the official `SHA256SUMS.txt`, and write Chinese-first and English release notes. Remote publication remains outside this task.



## 2026-12-07 r33 update

The latest local evidence keeps the decision **RC1 BLOCKED**. The current Release binary passed version and build checks. Chromium passed 19/19. The serial native WebView2 flow passed structured cleanup, AI Writing pane resizing with draft retention, and Prompt Studio preview/save/reopen. Clipboard preflight and native copy/paste failed. The current binary was not exercised with a local AI model. A current-payload diagnostic installer was compiled with a test AppId and withheld from installation and official candidate output. Formal-AppId install lifecycle acceptance remains blocked by the registered existing installation and lack of an isolated Windows environment.
