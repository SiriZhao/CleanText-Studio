# CleanText Studio v3.0.0-rc.1 engineering handover

Review date: 2026-12-07

## Current decision

**RC1 BLOCKED.** The current evidence supports a no-bundle Windows x64 diagnostic executable and partial product acceptance. A formal AppId installer has not passed isolated install, upgrade, launch, retention, uninstall, and reinstall checks. Current-binary AI inference is not verified, and native clipboard copy and paste failed in the latest recorded run.

## Takeover baseline

- The active worktree is `E:\CSDIY\Vibe Coding Project\CleanText-Studio\.worktrees\v3.0.0-product-experience` on `codex/v3.0.0-product-experience` at `35ac288e037f76d446a0372d8d6b6a449b771707`.
- The repository root worktree is separate and clean at `f9820cbb6d8d304ec05a658f6f0d46932f60c7a6`.
- The target worktree has 179 changed paths, including 109 staged paths, 88 unstaged paths, and 38 untracked paths. Staged and unstaged counts overlap. These changes predate this takeover and are preserved as the inherited baseline.
- The original task brief was found at `D:\Users\YOGA Pro16\Downloads\CTS_v3.0.0_rc1_Codex_Task.md` and read. An older continuation report says it was unavailable. That statement is stale and must be corrected.
- Existing reports include release readiness, UI/UX acceptance, performance, test matrix, preview.4 installer acceptance, and a December 6 continuation report. No handover report existed before this file.

## Existing evidence

- The current native executable is web/src-tauri/target/release/cleantext-studio.exe, version 3.0.0-rc.1, 15,536,640 bytes, SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc. It is a --no-bundle diagnostic build.
- Recorded passes include a Web production build with TypeScript checking, 55 Web tests, 493 Python non-GUI tests at 91.38% coverage, 5 release-profile Rust tests, translation validation for 12 catalogs, and Chromium E2E at 19/19.
- Current executable WebView2 checks passed structured cleanup, AI Writing pointer and keyboard pane resizing with draft retention, and Prompt Studio preview/save/reload. The r33 run measured 964 ms startup, 2,327 ms structured cleanup/render, 1,266 ms divider resize, and 4,022 ms Prompt Studio preview/save/reopen.
- Native clipboard write and paste failed in that run. Current-binary AI inference and model loading were not attempted. Earlier real-model results belong to an older executable.
- Existing screenshots are under `reports/screenshots/v3-rc1/`. Earlier native AI and Prompt Studio runs include successful tasks on an older executable, while the December 6 Prompt Studio attachment run timed out.
- The performance report contains source-level cleaning, document conversion, native startup/task measurements, and earlier local inference measurements. The current hash-linked native timing sample is not a repeatable latency distribution.
- A current-payload diagnostic installer is compiled and hash-verified under .tmp, but it was not installed. No official RC1 package, no checksum manifest, and no verified release notes. It records the existing formal AppId installation under `D:\Program Files\CleanText Studio` and says it was left untouched.

## Status by workstream

| Workstream | Status | Current evidence or remaining work |
|---|---|---|
| Phase 0 takeover | VERIFIED | Git baseline, branch, task brief, reports, native payload, installer sources, and existing evidence were reviewed. Process enumeration was restricted. `Get-CimInstance` could not access CIM, and `tasklist` returned a credential error. `netstat` showed no active connections, which does not establish a complete process inventory. |
| AI Writing and Prompt Studio | NEEDS_REVALIDATION | Chromium and the serial r33 native run verified responsive UI, resizing, text retention, cleanup, and Prompt Studio persistence. Current-binary model loading, inference, cancellation, and error recovery remain open. Native clipboard integration is PARTIAL because the Windows clipboard API failed in and outside the application. |
| Web and backend regression | NEEDS_REVALIDATION | Web, Python non-GUI, Rust release, translations, and Chromium passed at recorded scope. The latest GUI rerun emitted 40 pass markers, then exited with Windows code -1073740791 before the pytest summary. See reports/evidence/v3-rc1-validation-20261207-r33/python-gui-no-cov.log. Firefox and WebKit were not run. |
| Performance | NEEDS_REVALIDATION | Existing reports contain measurements and benchmark outputs. Repeat current source cleaning and the relevant release measurements after any optimization. Current startup/task observations are single samples. |
| Windows installer | BLOCKED | A disposable Windows VM or equivalent isolated user environment is unavailable in the recorded environment. The formal AppId is already registered to the existing installation. Compile or inspect only clearly labeled diagnostic artifacts until isolated lifecycle acceptance is available. |
| Final RC1 package | BLOCKED | Do not place an unaccepted package in the official candidate directory. Formal-AppId lifecycle, current-binary AI, clipboard, and remaining required acceptance are unresolved. |

## Takeover actions

1. Correct the task-document availability statement in the continuation report and its result record.
2. Resolve and verify native clipboard access in an interactive Windows desktop session.
3. Re-run the affected Web, Python, Rust, browser, native, and performance checks after source changes.
4. Build a current-payload diagnostic installer only if the installed compiler and payload checks permit it. Keep it outside the official candidate directory and do not launch it against the existing formal installation.
5. Update this report and the four RC1 acceptance reports with exact commands, exit codes, artifact hashes, and remaining external gates.

## Important paths

- Task brief: `D:\Users\YOGA Pro16\Downloads\CTS_v3.0.0_rc1_Codex_Task.md`
- Release readiness: `reports/V3_RC1_RELEASE_READINESS.md`
- UI/UX acceptance: `reports/V3_RC1_UI_UX_ACCEPTANCE.md`
- Performance: `reports/V3_RC1_PERFORMANCE_REPORT.md`
- Test matrix: `reports/V3_RC1_TEST_MATRIX.md`
- Preview.4 installer acceptance: `reports/WINDOWS_INSTALLER_PREVIEW4_ACCEPTANCE.md`
- Latest validation evidence: reports/evidence/v3-rc1-validation-20261207-r33/

## Latest effective commit

The target branch HEAD is `35ac288e037f76d446a0372d8d6b6a449b771707`. It predates the inherited product-experience modifications listed in the dirty worktree. No inherited changes were committed or discarded during takeover.

## 2026-12-07 r33 validation update

- Current Release no-bundle executable passed the Windows build and version checks. It is version 3.0.0-rc.1, 15,536,640 bytes, SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc.
- The serial native WebView2 run used isolated data, configuration, and profile directories. Startup was 964 ms. Structured cleanup rendered the expected table and three math blocks in 2,327 ms. AI Writing pointer and keyboard divider resizing preserved the draft in 1,266 ms. Prompt Studio preview, save, and reopen completed in 4,022 ms.
- Native acceptance is PARTIAL with runner exit code 2. Clipboard preflight and in-app copy and paste failed. PowerShell Get-Clipboard returned exit code 1 with ExternalException: Requested Clipboard operation did not succeed. Page and console error counts were zero.
- Chromium E2E completed 19/19 with exit code 0 in installed Chrome 158.0.8127.108. The durable result is reports/evidence/v3-rc1-validation-20261207-r33/chromium-e2e-result.json.
- Inno Setup 6.7.3 compiled a current-payload diagnostic installer using test AppId DDA1A9E4-3B5B-4303-8DC0-5EEA0B277392. The setup SHA-256 is d609f549776d329d847736e7263a3167cf0e48a0127bf6195daa0c03f92a3dc0. It remains under .tmp/v3rc1-diagnostic-r33-20261207/, is unsigned, was not installed, and is not an official candidate package.
- Current-binary AI model loading and inference were not run because no readable local GGUF model was available. Formal-AppId installation, upgrade, retention, uninstall, and reinstall acceptance remain blocked by the existing registered installation and lack of an isolated Windows environment.
- The release decision remains RC1 BLOCKED.

## Next concrete task

Provide an isolated Windows test environment and a readable local model, then rerun the formal installer lifecycle, current-binary AI flows, and clipboard acceptance. Keep the official candidate directory empty until those gates pass.
