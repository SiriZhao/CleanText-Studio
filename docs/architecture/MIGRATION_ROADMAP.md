# Migration Roadmap

The sequence keeps production paths usable while the new frontend earns parity. No step publishes or tags a new official release.

## Stage 0 — Baseline and spike

**Current state as of 2026-12-02** The shared React/Vite application, Tauri 2 shell, versioned Python JSON Lines sidecar, and Windows x64 build path are implemented in the product-experience worktree. The prototype remains as historical validation evidence. PySide6 remains the production desktop fallback.

The v2.5.5-r1 desktop comparison screenshots and existing Python/Web baselines are preserved. A comparable cold-start, idle-memory, large-file-latency, and installed-size benchmark has not been completed.

## Stage 1 — Contracts and build foundation

**Status** Windows protocol v1, packaged sidecar, Tauri command validation, a proposed Phase 1 UI contract, and three Rust boundary tests are implemented. Python protocol tests cover health, clean, convert, DOCX import/export, typed errors, cancellation handling, and the deep JSON recovery regression. Progress frames are produced by Python but are not yet surfaced in the React UI. Desktop cancellation currently terminates the owned sidecar process.

- Agree with Phase 1 on model inventory, download/load events, task cancellation, streaming, error categories, credentials, and result schemas.
- Add the versioned engine protocol and typed frontend adapter.
- Add slim native-built PyInstaller sidecar bundles to a separate artifact lane.
- Set up Windows, macOS, and Linux Tauri build jobs without replacing the existing PySide6 release jobs.
- Verify sidecar discovery, lifecycle, logs, malformed requests, resource limits, and cancellation.

Exit when all three CI targets build and the desktop UI can make a real local clean request without network access.

## Stage 2 — Shared React design system

**Status** Shared React entry points, CleanText tokens, light/dark/system themes, twelve locales, owned controls, mobile pane tabs, browser version checks, and browser scenarios are implemented. All eight production-browser scenarios passed in Chromium and WebKit. Firefox failed to launch because the restricted Windows runner denied its registry access. The Playwright parent process stayed open after passing scenario output, so the Windows executor did not return a final suite exit code.

- Port tokens, buttons, inputs, editors, dialogs, tabs, toasts, status bars, file queue, and empty/error/loading states.
- Define light, dark, and system palettes, spacing, typography, focus, contrast, reduced motion, RTL, and responsive breakpoints.
- Generate locale resources from one source and validate all twelve current locales.
- Build a component interaction matrix and keyboard-navigation checks.

Exit when the desktop and Web shells render the same React workspaces and pass visual review at desktop, tablet, and mobile widths.

## Stage 3 — Product workspaces

**Status** Text Cleaner and Format Converter run in the shared React application. Web import, cleaning, copy, TXT and DOCX export, and preset conversion passed browser interaction. A Windows Tauri Release WebView was launched with UI Automation, sent a real cleaning request through the packaged Python Sidecar, and displayed its result. Phase 1-dependent AI actions remain explicitly unavailable pending the backend adapter.

- Migrate Text Cleaner first while preserving current presets, rules, shortcuts, statistics, import, copy, and export.
- Migrate Format Converter with Python AST, DOCX fidelity, legacy DOC capability, previews, warnings, progress, and cancellation.
- Integrate AI Writing, Prompt Studio, and model management through the approved Phase 1 contract.
- Migrate settings, privacy, about/help, voluntary sponsor options, and update notifications.
- Keep old PySide6 paths available until each workspace meets its feature and regression gates.

Exit when all supported platform capabilities have explicit behavior and existing core regression suites pass.

## Stage 4 — Distribution rehearsal

**Status** Windows Tauri Release executable and portable ZIP candidate were built. MSI bundling is blocked by Windows Installer service access in this runner. NSIS bundling is blocked by Windows loader error 623. macOS and Linux have not been built locally. Signing, update installation, rollback, and cross-platform package checks remain open.

- Produce internal, non-public candidate installers on native runners.
- Compare measured bundle size, clean startup, idle memory, processing latency, and cancellation with the baseline.
- Exercise signing, SBOM/provenance, SHA-256, signed updater artifacts, stable/prerelease selection, install, rollback, and interrupted updates.
- Run install/uninstall and data-migration tests on clean Windows, macOS, and Linux images.

Exit when maintainers can reproduce release assets and recovery steps without publishing them.

## Stage 5 — Controlled cutover

- Ship a clearly named preview channel for volunteer validation.
- Review crash reports and performance measurements without collecting document contents or API keys.
- Decide whether to retain or retire PySide6 only after a documented acceptance review.
- Update docs and packaging in a dedicated release change. Promote through the existing release approval process.

## Rollback

During Stages 1–4, the current PySide6 branch remains the fallback desktop application and the current static Web build remains deployable. Do not remove the old CI jobs, build specs, or release assets until a later release has met the cutover gates and a rollback artifact is available.
