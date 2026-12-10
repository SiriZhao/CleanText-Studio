# CleanText Studio v3.0.0-rc.1 test matrix

Date of evidence review: 2026-12-07

The latest native commands, exit codes, counts, and executable identity are recorded in reports/evidence/v3-rc1-validation-20261207-r34/. The latest isolated GUI rerun is in reports/evidence/v3-rc1-validation-20261207-r35/python-gui/. Earlier passing runs remain tied to their recorded binaries.

## Build and automated checks

| Area | Result | Evidence |
|---|---|---|
| TypeScript and Web Vite production build | **PASS** | `npm run build:e2e` exited 0 and includes typechecking. The desktop production build also completed. Both builds emitted a `PromptEditor` chunk-size warning. |
| Windows x64 Tauri release build | **PASS, NO-BUNDLE DIAGNOSTIC BUILD** | --no-bundle produced a 15,536,640-byte executable with product version 3.0.0-rc.1 and SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc. The build exited 0. |
| Web unit tests | **PASS** | `npm test` passed 55 tests in 7 files. |
| Python non-GUI tests | **PASS** | 493 tests passed with exit code 0 and 91.38% combined cleaner, document, and math coverage. The current log is `.tmp/v3rc1-python-core-current-rerun.log`. |
| Rust formatting | **PASS** | `cargo fmt --manifest-path web/src-tauri/Cargo.toml -- --check` passed. |
| Rust unit tests | **PASS, RELEASE PROFILE** | `cargo test --manifest-path web/src-tauri/Cargo.toml --locked --release` passed all 5 tests. The debug-profile attempt stalled during Tauri dependency compilation under the read-only Cargo cache. [Release test log](evidence/v3-rc1-validation-20261206-r30/cargo-test-release.log) |

## Current native application flows

The earlier full native pass completed 8 scenarios on 2026-12-05 with executable SHA 8cb2e8b366ec1037836c8a247e8b1410eb1a44b4cfbc0714a45271eff9731c3a. A 2026-12-06 run on SHA b32a11dc6cf2f2bc39d109dcb59ea7af7822865895e29547df773788888af64f completed four scenarios, then timed out while optimizing a Prompt Studio objective. The latest r34 native run used executable SHA b569ddca and passed isolated-profile structured cleanup, divider resizing, Prompt Studio save/reopen, and startup measurement. Native clipboard copy/paste failed and no model was loaded. Current result is PARTIAL in reports/evidence/v3-rc1-validation-20261207-r34/native-non-ai/native-non-ai-acceptance.json. Current-binary AI generation, Diff, cancellation, and Prompt Studio inference remain unverified.

| Scenario | Last passing result, executable SHA `8cb2e8b3…` |
|---|---|
| Load the sample and clean structured text before model loading | **PASS** |
| Load cached Qwen 3.5 2B offline | **PASS** |
| Generate an academic rewrite, inspect Diff, and apply a selected change | **PASS** |
| Compare Prompt Studio saved versions | **PASS** |
| Run Prompt Studio tests against two local models | **PASS** |
| Compress a long prompt and preserve version recovery | **PASS** |
| Add project attachments, optimize the prompt, and recover a saved version | **PASS** |
| Clean text while real model inference streams | **PASS** |

The prior passing run's timing record is [current-native-e2e-20261205-r3.json](evidence/v3-rc1-performance/current-native-e2e-20261205-r3.json). The 2026-12-06 partial run captured [AI Writing](screenshots/v3-rc1/ai-writing-native-after-heading-fix.png) and the [Prompt Studio timeout](screenshots/v3-rc1/prompt-studio-native-attachment-timeout-20261206.png).

## UI and browser checks

| Check | Result | Evidence |
|---|---|---|
| Chromium browser E2E | **PASS, 19/19** | Chrome 158.0.8127.108 and the single-process Vite and Playwright runner completed all 19 cases with exit code 0. Result record: reports/evidence/v3-rc1-validation-20261207-r33/chromium-e2e-result.json. |
| Firefox and WebKit | **NOT RUN** | Browser installation failed while resolving the Playwright download hostnames. [Browser installation log](evidence/v3-rc1-validation-20261206-r21/playwright-browser-install.log) |
| Workspace title alignment at 1280 by 820 | **PASS, FOCUSED** | Text cleanup and File conversion titles both remained on one line in current production assets. Screenshots and structured evidence are in `reports/evidence/v3-rc1-ui/desktop-heading-layout-20261206.json` and `reports/screenshots/v3-rc1/`. |
| AI Writing responsive layout at 390 by 844 | **PASS, TARGETED** | Chromium passed source-pane positioning, draft retention, Focus mode, horizontal fit, and pointer and keyboard resizing. [390×844 screenshot](screenshots/v3-rc1/ai-writing-390x844-final.png) |
| Prompt Studio label wrapping at 1280 by 720 | **PASS, TARGETED** | The “Include this section” and “Required” labels stay on one line. Screenshot is `reports/screenshots/v3-rc1/prompt-studio-1280x720-final.png`. |
| Native AI Writing divider and draft retention | **PASS, R34** | Pointer and keyboard resizing retained the draft on the current executable. Native generation and Diff remain unverified. Evidence: reports/evidence/v3-rc1-validation-20261207-r34/native-non-ai/native-non-ai-acceptance.json. |
| Native Prompt Studio | **PARTIAL, R34** | Template preview, creation, save, and reopen passed. Copy and paste failed. AI inference remains unverified. Evidence: reports/evidence/v3-rc1-validation-20261207-r34/native-non-ai/native-non-ai-acceptance.json. |
| Theme and full locale matrix | **PARTIAL** | The current Chromium suite covered all 12 interface locales, Arabic RTL, and theme switching. The full locale, theme, and RTL combinations remain open for the current Windows executable. |
| Accessibility, keyboard, minimum window, and high-DPI matrix | **NOT VERIFIED AS A COMPLETE MATRIX** | The targeted flows do not cover every focus transition, resize keyboard control, minimum-size layout, display scale, or modal recovery state. |

## Python GUI and browser runner boundaries

The grouped GUI pytest processes passed their assertions, then exited with Windows code `-1073740791`. The repeatable isolated runner passed all 40 assertions across 24 modules with exit code 0 in r35. Its summary and per-module logs are under `reports/evidence/v3-rc1-validation-20261207-r35/python-gui/`.

## Installer lifecycle matrix

| Scenario | Result |
|---|---|
| Compile installer source with isolated test AppId and current native payload | **PASS, DIAGNOSTIC ONLY** |
| Launch the r20 historical diagnostic package from the verifier | **BLOCKED AT REGISTRY PREFLIGHT** |
| Default folder resolves from actual Windows Shell and environment profile | **PREFLIGHT PASS, HISTORICAL ENVIRONMENT** |
| Isolated fresh installation and registration | **PASS, HISTORICAL TEST APPID PACKAGE** |
| Writable custom directory | **PASS, HISTORICAL TEST APPID PACKAGE** |
| Protected path and administrator choice | **NOT VERIFIED** |
| v2.5.5-r1 payload fixture upgrade with isolated test AppId | **PASS, HISTORICAL DIAGNOSTIC ONLY** |
| Existing formal-AppId v2.5.5 upgrade | **NOT VERIFIED** |
| Cancel, failed-install rollback, and duplicate install | **NOT VERIFIED** |
| Installed application launch and Start Menu shortcut registration | **PASS, HISTORICAL TEST APPID PACKAGE** |
| Prompt configuration and model-data fixture retention | **PASS, FILE FIXTURES ONLY** |
| Prompt Studio IndexedDB asset persistence through installed UI | **NOT RUN** |
| Overwrite reinstall, uninstall, and reinstall | **PASS, HISTORICAL TEST APPID PACKAGE** |

The r20 diagnostic package used test AppId B82E5D11-37F3-4A8C-9EC9-5CB8F82C4030, payload SHA 7fa6bb72, and setup SHA-256 3b360b14d788f41dc015aba35bddbc560cc21fd7b2786727b40ce5dfe8ebb6d3. It is historical and does not contain the r33 payload. Its verifier stopped before launch with Requested registry access is not allowed. The user confirmed no VM is available for formal AppId lifecycle acceptance. The existing host installation was preserved. Current diagnostic identity is reports/evidence/v3-rc1-validation-20261207-r33/installer/diagnostic-build-r33.json.

## Local model and document checks

| Check | Result | Evidence |
|---|---|---|
| Qwen 3.5 2B offline CPU generation | **PASS, HISTORICAL TARGETED RUN** | Streaming, cancellation, tokenizer counts, and network-disabled operation passed on a prior build. |
| Qwen 3.5 4B offline CPU generation | **PASS, HISTORICAL TARGETED RUN** | Generation completed with the network disabled on a prior build. |
| DOCX export and Markdown import round trip | **PASS, TARGETED** | Five repeats preserved 433 headings and 17 tables with stable output hashes. Timings are in `reports/evidence/v3-rc1-performance/document-roundtrip-20261205.json`. |
| Final installer-linked document flow | **NOT VERIFIED** | No accepted installer exists yet. |

## Result

**RC1 BLOCKED.** The automated build, 55 Web unit tests, 493 Python non-GUI tests, 40 Python GUI assertions through the isolated runner, 5 Rust tests, 19 Chromium scenarios, and current native cleaning checks passed at their recorded scope. Native AI inference, current-package installation in an isolated Windows environment, clipboard integration, and full native accessibility and display matrices remain open. The formal installer lifecycle and release artifacts remain gated.



## 2026-12-07 r33 test update

- Release no-bundle build passed with executable SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc and version 3.0.0-rc.1.
- Chromium E2E passed 19/19 with exit code 0 using Chrome 158.0.8127.108. The durable result is reports/evidence/v3-rc1-validation-20261207-r33/chromium-e2e-result.json.
- Serial native WebView2 acceptance passed cleanup, AI Writing divider resizing with draft retention, and Prompt Studio preview/save/reopen. It returned exit code 2 because clipboard copy and paste failed. The runner recorded no page or console errors.
- Python non-GUI evidence remains 493 passed at 91.38% coverage. The GUI suite remains unresolved because the combined process exits with Windows code -1073740791 after 25 of 40 assertions, while isolated module runs previously passed 40 assertions.
- Formal-AppId install lifecycle, current-binary AI inference, Firefox/WebKit, and complete native accessibility and high-DPI coverage remain unverified.

## 2026-12-07 r34 follow-up

| Check | Result | Evidence |
|---|---|---|
| Python GUI modules, isolated runner | **PASS, 40/40** | Python 3.14.3 from the worktree `.venv` ran 24 GUI modules in separate processes. Every module exited 0. The repeatable runner is `scripts/run_gui_tests_isolated.py`. Logs and summary are in `reports/evidence/v3-rc1-validation-20261207-r34/python-gui/isolated-runner-rerun/`. |
| Combined Python GUI process | **PARTIAL, PROCESS EXIT AFTER ASSERTIONS** | The main and I18n group passed 25 tests, then exited `-1073740791`. The theme group passed 15 tests, then exited with the same code. Group logs are in the r34 GUI evidence directory. The isolated runner completed all 40 assertions with zero failed modules. |
| Current native clipboard flow | **PARTIAL** | The r34 current-binary run repeated the failed clipboard write and read. The pinned plugin returned `ClipboardOccupied`. A separate outer PowerShell plain-text query succeeded before the run with zero characters. The runner's child PowerShell query failed with `ExternalException`. Evidence is in `clipboard-preflight-r34.json` and `native-non-ai/native-non-ai-acceptance.json`. |
| Current Release model-free performance | **PASS, 20 SAMPLES** | Five WebView2 cleanup samples per input size completed on the current executable. Startup was one observation. Output hashes matched within every size. Details are in `performance/performance-summary-cleaning-only-r34.json` and the raw candidate record. |
| Current native AI model inventory | **NOT RUN, NO LOCAL MODEL** | No readable GGUF file was found in the 12 checked app, cache, and model directories. Inventory is `local-model-inventory-r34.json`. |
| Current diagnostic installer lifecycle | **BLOCKED AT READ-ONLY PREFLIGHT** | The verifier exited 1 at `Get-ItemProperty` line 297 with `Requested registry access is not allowed`. It did not launch Setup or modify registry state. Log and result are in `installer/diagnostic-installer-verification-r34.log` and `.json`. |

The native Release executable remains SHA-256 `b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc`. The r34 checks did not change product source code.

## 2026-12-07 r35 follow-up

The Ruff-checked isolated GUI runner was rerun with the worktree `.venv` interpreter. It completed 24 modules and 40 assertions with exit code 0. This confirms the isolated GUI entry point. The grouped process exit remains a separate process stability issue. No product source code changed in r35.
