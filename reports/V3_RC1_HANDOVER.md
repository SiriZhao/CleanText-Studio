# CleanText Studio v3.0.0-rc.1 engineering handover

Review date: 2026-12-07

## Current decision

**RC1 BLOCKED.** The current evidence supports a no-bundle Windows x64 diagnostic executable and partial product acceptance. A formal AppId installer has not passed isolated install, upgrade, launch, retention, uninstall, and reinstall checks. Current-binary AI inference is not verified, and native clipboard copy and paste failed in the latest recorded run.

## Takeover baseline

- The active worktree is `E:\CSDIY\Vibe Coding Project\CleanText-Studio\.worktrees\v3.0.0-product-experience` on `codex/v3.0.0-product-experience`. The inherited product implementation baseline is `35ac288e037f76d446a0372d8d6b6a449b771707`. The current branch head before the r35 report/evidence update is `9cca2353834c5683a3618af2c88664adbc5e0d43`.
- The repository root worktree is separate and clean at `f9820cbb6d8d304ec05a658f6f0d46932f60c7a6`.
- The target worktree contains extensive inherited staged, unstaged, and untracked changes. They are preserved. Local RC1 commits will be path-limited so those changes remain out of the commit.
- The original task brief was found at `D:\Users\YOGA Pro16\Downloads\CTS_v3.0.0_rc1_Codex_Task.md` and read. An older continuation report says it was unavailable. That statement is stale and must be corrected.
- Existing reports include release readiness, UI/UX acceptance, performance, test matrix, preview.4 installer acceptance, and a December 6 continuation report. No handover report existed before this file.

## Existing evidence

- The current native executable is web/src-tauri/target/release/cleantext-studio.exe, version 3.0.0-rc.1, 15,536,640 bytes, SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc. It is a --no-bundle diagnostic build.
- Recorded passes include a Web production build with TypeScript checking, 55 Web tests, 493 Python non-GUI tests at 91.38% coverage, 5 release-profile Rust tests, translation validation for 12 catalogs, and Chromium E2E at 19/19.
- Current executable WebView2 checks in r34 passed structured cleanup, AI Writing pointer and keyboard pane resizing with draft retention, and Prompt Studio preview/save/reload. The r34 Release performance series recorded a single 716.8 ms startup observation and five cleanup samples at each of four input sizes.
- Native clipboard write and paste failed in that run. Current-binary AI inference and model loading were not attempted. Earlier real-model results belong to an older executable.
- Existing screenshots are under `reports/screenshots/v3-rc1/`. Earlier native AI and Prompt Studio runs include successful tasks on an older executable, while the December 6 Prompt Studio attachment run timed out.
- The performance report contains source-level cleaning, document conversion, native startup/task measurements, and earlier local inference measurements. The current hash-linked native timing sample is not a repeatable latency distribution.
- A current-payload diagnostic installer is compiled and hash-verified under .tmp, but it was not installed. No official RC1 package, no checksum manifest, and no verified release notes. It records the existing formal AppId installation under `D:\Program Files\CleanText Studio` and says it was left untouched.

## Status by workstream

| Workstream | Status | Current evidence or remaining work |
|---|---|---|
| Phase 0 takeover | VERIFIED | Git baseline, branch, task brief, reports, native payload, installer sources, and existing evidence were reviewed. Process enumeration was restricted. `Get-CimInstance` could not access CIM, and `tasklist` returned a credential error. `netstat` showed no active connections, which does not establish a complete process inventory. |
| AI Writing and Prompt Studio | NEEDS_REVALIDATION | Chromium and the serial r33 native run verified responsive UI, resizing, text retention, cleanup, and Prompt Studio persistence. Current-binary model loading, inference, cancellation, and error recovery remain open. Native clipboard integration is PARTIAL because the Windows clipboard API failed in and outside the application. |
| Web and backend regression | NEEDS_REVALIDATION | Web, Python non-GUI, Rust release, translations, and Chromium passed at recorded scope. The r35 isolated GUI runner completed 24 modules and 40 assertions with exit code 0. Grouped GUI processes still exit `-1073740791` after their assertions. Firefox and WebKit were not run. |
| Performance | NEEDS_REVALIDATION | The r34 Release run measured five cleanup samples at four input sizes and one startup observation. No matched before/after baseline, memory series, or model-loaded measurement was captured. Repeat measurements after any optimization. |
| Windows installer | BLOCKED | A disposable Windows VM or equivalent isolated user environment is unavailable in the recorded environment. The formal AppId is already registered to the existing installation. Compile or inspect only clearly labeled diagnostic artifacts until isolated lifecycle acceptance is available. |
| Final RC1 package | BLOCKED | Do not place an unaccepted package in the official candidate directory. Formal-AppId lifecycle, current-binary AI, clipboard, and remaining required acceptance are unresolved. |

## Takeover actions

1. Obtain an isolated Windows test environment for formal-AppId fresh install, upgrade, data retention, uninstall, and reinstall acceptance. The formal AppId is already registered on the host.
2. Provide a readable local GGUF model to verify current-binary AI Writing and Prompt Studio generation, streaming, cancellation, and recovery.
3. Repeat native clipboard acceptance in an interactive desktop where the Windows clipboard can be opened by both PowerShell and Tauri.
4. Complete remaining native accessibility, display-scale, minimum-window, modal-recovery, and non-Chromium browser checks.
5. Keep the official RC1 installer, checksum manifest, and release notes withheld until all required release gates pass.

## Important paths

- Task brief: `D:\Users\YOGA Pro16\Downloads\CTS_v3.0.0_rc1_Codex_Task.md`
- Release readiness: `reports/V3_RC1_RELEASE_READINESS.md`
- UI/UX acceptance: `reports/V3_RC1_UI_UX_ACCEPTANCE.md`
- Performance: `reports/V3_RC1_PERFORMANCE_REPORT.md`
- Test matrix: `reports/V3_RC1_TEST_MATRIX.md`
- Preview.4 installer acceptance: `reports/WINDOWS_INSTALLER_PREVIEW4_ACCEPTANCE.md`
- Latest native and performance evidence: `reports/evidence/v3-rc1-validation-20261207-r34/`.
- Latest isolated GUI evidence: `reports/evidence/v3-rc1-validation-20261207-r35/python-gui/`.

## Latest effective commit

The latest product implementation commit at takeover was `35ac288e037f76d446a0372d8d6b6a449b771707`. It predates the inherited product-experience modifications listed in the dirty worktree. The r33 checkpoint records reports and validation evidence only. No inherited changes were committed or discarded during takeover.

## 2026-12-07 r33 validation update

- Current Release no-bundle executable passed the Windows build and version checks. It is version 3.0.0-rc.1, 15,536,640 bytes, SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc.
- The serial native WebView2 run used isolated data, configuration, and profile directories. Startup was 964 ms. Structured cleanup rendered the expected table and three math blocks in 2,327 ms. AI Writing pointer and keyboard divider resizing preserved the draft in 1,266 ms. Prompt Studio preview, save, and reopen completed in 4,022 ms.
- Native acceptance is PARTIAL with runner exit code 2. Clipboard preflight and in-app copy and paste failed. PowerShell Get-Clipboard returned exit code 1 with ExternalException: Requested Clipboard operation did not succeed. Page and console error counts were zero.
- Chromium E2E completed 19/19 with exit code 0 in installed Chrome 158.0.8127.108. The durable result is reports/evidence/v3-rc1-validation-20261207-r33/chromium-e2e-result.json.
- Inno Setup 6.7.3 compiled a current-payload diagnostic installer using test AppId DDA1A9E4-3B5B-4303-8DC0-5EEA0B277392. The setup SHA-256 is d609f549776d329d847736e7263a3167cf0e48a0127bf6195daa0c03f92a3dc0. It remains under .tmp/v3rc1-diagnostic-r33-20261207/, is unsigned, was not installed, and is not an official candidate package.
- Current-binary AI model loading and inference were not run because no readable local GGUF model was available. Formal-AppId installation, upgrade, retention, uninstall, and reinstall acceptance remain blocked by the existing registered installation and lack of an isolated Windows environment.
- The release decision remains RC1 BLOCKED.

## Next concrete task

Obtain an isolated Windows test environment and readable local model, then rerun the formal installer lifecycle, current-binary AI flows, and clipboard acceptance. Complete the remaining UI and browser acceptance before producing any official RC1 package.

## 2026-12-07 r34 validation update

- The current Release executable remained version `3.0.0-rc.1`, 15,536,640 bytes, SHA-256 `b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc`.
- Native structured cleanup, AI Writing pane resizing with draft retention, and Prompt Studio preview/save/reopen passed. Clipboard write and read failed with `ClipboardOccupied`. Current-binary AI inference was not run because no readable local GGUF model was found.
- Five model-free cleanup samples completed at each of four sizes. Startup was one 716.8 ms observation. Raw and summarized data are under `reports/evidence/v3-rc1-validation-20261207-r34/performance/`.
- The diagnostic installer verifier stopped before Setup launch at its registry preflight with `Requested registry access is not allowed`; it made no registry changes. Formal installer lifecycle acceptance remains blocked.

## 2026-12-07 r35 continuation

The isolated GUI runner was rerun after its Ruff autofix. All 24 modules passed with 40 assertions, exit code 0, using the worktree `.venv` Python 3.14.3. Ruff and the runner help command also exited 0. Machine-readable results and per-module logs are under `reports/evidence/v3-rc1-validation-20261207-r35/python-gui/`.

No product source code changed in this continuation. The latest native UI and model-free Release performance evidence remain r34, tied to executable SHA-256 `b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc`. The formal-AppId lifecycle is blocked by the existing host registration and lack of an isolated Windows environment. Native clipboard acceptance failed again in r34, and current-binary AI inference remains unverified because no readable local model was found.

Two attempts to remove the generated r34 WebView2 `profile` and `config` folders were rejected because automatic approval review timed out. The folders remain; acceptance JSON and screenshots were preserved. The r35 reports, runner, and GUI evidence form the local acceptance commit scope. Inherited product changes remain outside that scope. No remote push or publication occurred.
