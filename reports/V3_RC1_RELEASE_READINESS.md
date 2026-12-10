# CleanText Studio v3.0.0-rc.1 release readiness

Review date: 2026-12-07

> Latest isolated GUI validation is in reports/evidence/v3-rc1-validation-20261207-r35/python-gui/. Latest native and performance evidence is in reports/evidence/v3-rc1-validation-20261207-r34/. The current no-bundle diagnostic executable is SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc.

## Decision

**RC1 BLOCKED.** The current no-bundle diagnostic executable is SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc, 15,536,640 bytes, with product version 3.0.0-rc.1. Web production build, 55 Web unit tests, 493 Python non-GUI tests at 91.38% coverage, Chromium 19/19, and the targeted native no-AI task flow pass at their recorded scope. Native clipboard copy and paste remain PARTIAL, current-binary AI inference is not verified, and the formal AppId install lifecycle is blocked. No installer was built for the formal AppId.

The r34 native run repeated the clipboard failure and confirmed the AI Writing and Prompt Studio no-model paths. A fresh r35 run of the isolated Python GUI runner passed 40/40 assertions across 24 modules with exit code 0. The separate grouped GUI commands still exit `-1073740791` after their assertions. Current Release model-free performance completed five samples at four sizes. The formal AppId installer lifecycle remains unverified.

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
| Python GUI suite | **PASS, ISOLATED MODULE RUNNER 40/40** | The r35 runner used the worktree `.venv` Python 3.14.3, ran 24 modules in separate processes, and exited 0. Logs and summary are in `reports/evidence/v3-rc1-validation-20261207-r35/python-gui/`. Grouped runs still exit `-1073740791` after assertions. |
| Current native WebView2 task flows | **PARTIAL, CURRENT EXECUTABLE** | The r34 run passed structured cleanup, AI Writing pointer and keyboard divider resizing with draft retention, and Prompt Studio preview, save, and reopen. Copy and Paste failed with `ClipboardOccupied`. Evidence is in `reports/evidence/v3-rc1-validation-20261207-r34/native-non-ai/`. |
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

The working branch is `codex/v3.0.0-product-experience`. The inherited product implementation baseline is `35ac288e037f76d446a0372d8d6b6a449b771707`; HEAD before the r35 report/evidence update was `9cca2353834c5683a3618af2c88664adbc5e0d43`. This worktree contains extensive inherited staged, unstaged, and untracked changes. The current executable was built from that dirty worktree, so its recorded hash identifies the payload and does not represent a clean commit build.

- AI Writing and Prompt Studio interaction evidence is indexed in [`V3_RC1_UI_UX_ACCEPTANCE.md`](V3_RC1_UI_UX_ACCEPTANCE.md) and `reports/screenshots/v3-rc1/`.
- Source and native GUI timing data is indexed in V3_RC1_PERFORMANCE_REPORT.md, reports/evidence/v3-rc1-performance/, and reports/evidence/v3-rc1-validation-20261207-r33/.
- Individual test outcomes and the incomplete GUI and runner checks are listed in [`V3_RC1_TEST_MATRIX.md`](V3_RC1_TEST_MATRIX.md).
- The current r33 diagnostic package identity, setup hash, and compiler output are recorded in reports/evidence/v3-rc1-validation-20261207-r33/installer/. The installer is unsigned, was not installed, and uses a diagnostic AppId.
- The earlier preview.4 special-folder failure and this RC1 follow-up are recorded in [`WINDOWS_INSTALLER_PREVIEW4_ACCEPTANCE.md`](WINDOWS_INSTALLER_PREVIEW4_ACCEPTANCE.md).

## Remaining acceptance work

1. Obtain access to an isolated Windows VM/Sandbox administrator session, which is not available in this run, then exercise formal-AppId fresh install, v2.5.5 upgrade, custom/protected directories, elevation choice, cancellation/rollback, shortcut, launch, Prompt Studio IndexedDB/model retention, uninstall, and reinstall.
2. Run current-binary AI Writing and Prompt Studio flows with a verified local model, including generation, streaming, cancellation, and attachment optimization. Current-binary inference remains unverified.
3. The isolated Python GUI runner now passes all 40 assertions across 24 modules. The grouped-process exit `-1073740791` remains recorded. Finish native high-DPI, minimum-window, keyboard, accessibility, modal recovery, and non-Chromium browser checks.
4. After every gate passes, build the formal-AppId installer from the hash-verified executable, rerun key lifecycle flows on that package, generate the official `SHA256SUMS.txt`, and write Chinese-first and English release notes. Remote publication remains outside this task.



## 2026-12-07 r33 update

The latest local evidence keeps the decision **RC1 BLOCKED**. The current Release binary passed version and build checks. Chromium passed 19/19. The serial native WebView2 flow passed structured cleanup, AI Writing pane resizing with draft retention, and Prompt Studio preview/save/reopen. Clipboard preflight and native copy/paste failed. The current binary was not exercised with a local AI model. A current-payload diagnostic installer was compiled with a test AppId and withheld from installation and official candidate output. Formal-AppId install lifecycle acceptance remains blocked by the registered existing installation and lack of an isolated Windows environment.

## 2026-12-07 r34 update

The release decision remains **RC1 BLOCKED**. The current Windows Release executable and r34 evidence use the same executable hash. The native cleanup, resize, and Prompt Studio persistence flows passed. Clipboard copy and paste returned `ClipboardOccupied`; the error does not identify the lock owner. The new isolated GUI runner passed 40/40 assertions across 24 modules. Combined GUI processes still returned `-1073740791` after their pass summaries. Model-free Release timing completed, while current-binary AI inference remains unverified because no local GGUF model was found.

The current diagnostic installer verifier stopped at its registry safety preflight with `Requested registry access is not allowed`. Setup did not launch. The formal-AppId installation and lifecycle checks remain gated by the existing registered installation and unavailable isolated Windows environment. The official RC1 installer, checksum manifest, and release notes remain withheld. No remote publication occurred.

## 2026-12-07 r35 continuation

The isolated GUI runner was rerun after its Ruff autofix. All 24 modules passed with 40 assertions, exit code 0, using the worktree `.venv` Python 3.14.3. Ruff and the runner help command also exited 0. Machine-readable results and per-module logs are under `reports/evidence/v3-rc1-validation-20261207-r35/python-gui/`.

No product source changed in this continuation. The r34 native and performance evidence remains tied to executable SHA-256 `b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc`. Clipboard integration remains PARTIAL, current-binary AI inference is unverified, and formal-AppId lifecycle acceptance remains blocked. No official RC1 installer, checksum manifest, or release note was produced. No remote push or publication occurred.
