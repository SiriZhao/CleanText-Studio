# Technology Stack Decision

**Decision status** Adopt for the independent migration candidate. Production cutover remains conditional.

**Updated** 2026-12-02

## Decision

Adopt React, TypeScript, and Vite as the shared presentation layer for Web and Desktop. Keep the Python document and text engines as the desktop source of truth. Use Tauri 2 as the leading desktop shell candidate and communicate with a narrowly scoped, persistent PyInstaller sidecar through a versioned JSON Lines contract.

Do not switch the production desktop executable or release workflow during this decision spike. Keep PySide6 runnable as the rollback path until native builds, feature parity, packaging, signing, and performance gates pass on all three desktop operating systems.

The prototype in `architecture-spike/react-tauri-python` established the initial React build and Python engine protocol. The product-experience worktree now has a shared React application, a compiled Rust shell, and a Windows sidecar. This work is still a migration candidate and does not approve replacing the PySide6 release path.

## Comparison

| Route | Reuse | Core integration | Distribution | Decision |
|---|---|---|---|---|
| PySide6 Widgets | Existing desktop code | Direct Python calls | Existing PyInstaller workflow | Keep as stable fallback; it does not share the Web UI |
| PySide6 with Qt Quick/QML | Python core and workbench preferences | QML needs property and signal bridges for editor state and lifecycle | Requires Qt Quick runtime, platform plugins, and updated packaging | Validated a small TextArea prototype at scale 2.0. A separate QML view tree adds maintenance for the Web target. |
| React + Tauri 2 + Python sidecar | One React UI for Web and Desktop | Sidecar can call the established Python modules | MSI/NSIS, macOS bundles, and Linux packages require per-platform CI | Preferred pilot; validate signing, installer behavior, size, startup, and native APIs |
| Electron + Python sidecar | One React UI for Web and Desktop | Same JSON Lines boundary | Broad ecosystem, with a bundled browser runtime | Keep as a fallback if Tauri's native integration blocks delivery; runtime duplication is an avoidable cost |

Tauri documents sidecar bundling and scoped shell permissions. It supports Windows, macOS, and Linux desktop targets, while requiring native build prerequisites that vary by operating system. Its updater verifies signed bundles and therefore introduces release-signing key custody as a new release requirement. Sources include [Tauri sidecars](https://v2.tauri.app/develop/sidecar/), [Tauri shell plugin](https://github.com/tauri-apps/plugins-workspace/blob/v2/plugins/shell/README.md), [Tauri prerequisites](https://tauri.app/start/prerequisites/), and [Tauri updater](https://v2.tauri.app/plugin/updater/).

## Framework choices

- **React + TypeScript + Vite** are the shared UI target. The current Web conversion modules remain reusable during the component migration.
- **Tailwind CSS 4** supplies utility composition. CleanText tokens and components own the visual language rather than default shadcn styling.
- **Radix UI** provides accessible primitives where native behavior is insufficient. Product wrappers define labels, spacing, states, and keyboard behavior.
- **Lucide React** supplies one consistent icon set.
- **Motion** is limited to short workspace transitions and reduced-motion-aware feedback.
- **Vitest and Playwright** cover component behavior and real browser flows.
- **Zustand is deferred.** The prototype has local editor state and one engine request boundary. Add a store only when cross-page or asynchronous model workflows demonstrate shared-state complexity.
- **shadcn/ui is a component-authoring convention, not a runtime dependency.** Keep owned components in the repository and review every primitive before adoption.

## Desktop process boundary

The Tauri WebView should receive no shell plugin permissions. A typed Rust command starts the fixed packaged engine sidecar and relays validated requests. The WebView does not choose arbitrary programs, arguments, or process IDs. Native file selection, secure credential storage, update checks, and OS integration should each be exposed through small, explicit adapters with their own permission scopes.

The Python engine process receives a request ID, operation name, schema version, bounded payload, and cancellation token. It returns one structured result or a typed error per request. Stdout is reserved for protocol frames. Diagnostics go to stderr. API keys, full file paths, and user content are never sent to remote update services.

## Acceptance gates before production switch

1. Tauri development build and production bundle succeed on Windows, macOS, and Linux CI.
2. PyInstaller sidecar starts and stops cleanly, returns deterministic protocol responses, cancels work, and handles malformed or oversized requests.
3. Existing cleaning, DOCX, formula, table, and legacy DOC regression suites pass without reduced coverage.
4. Web and Desktop React routes exercise the same navigation and component tree. Platform differences come from capability adapters.
5. Install size, cold start, idle memory, large-document latency, and cancellation are compared against a versioned PySide6 baseline using the same machines and fixtures.
6. Code signing, signed updater artifacts, asset names, release provenance, and rollback are rehearsed without publishing a public release.
7. Keyboard, screen-reader names, theme following, all twelve locales, and Arabic RTL pass automated and visual review.

## Consequences

The decision allows a shared UI while preserving the Python engine. It adds a Rust shell and a process protocol that must be tested and maintained. Native packaging and updater signing remain unproven on this host, so release conversion is not approved by this document alone.

## Evidence from the spike

| Check | Observed result | Limit |
|---|---|---|
| React production build | Passed with Vite 8.4.0. JavaScript bundle 436.51 kB, 137.71 kB gzip. CSS 14.62 kB, 4.26 kB gzip. | Includes the prototype controls and motion library, not a complete product. Rolldown reported harmless `use client` directive warnings from Radix and Motion packages. |
| Browser interaction | Playwright passed source editing, browser cleanup, theme selection, tab navigation, 390 px layout width, and no page errors. | Chrome on this Windows host only. |
| Python protocol | Health, clean, and typed unsupported-operation responses passed against the Python interpreter and the packaged executable. | Windows x64 only. The spike has no cancellation or conversion operation yet. |
| PyInstaller sidecar | One-file Windows x64 executable built successfully at 34,713,927 bytes. | Sidecar size only, not the combined installer. |
| Tauri environment | `tauri info` recognized Windows WebView2, MSVC, React, Vite, Tauri 2.13.0, and shell plugin 2.6.0. It reported Rust and Cargo absent. | No Rust compilation, native Tauri launch, installer, memory, or startup measurement was possible in the spike. |

These measurements establish feasibility of the React Web layer and Python transport. They do not establish a performance improvement over the current desktop executable. Cross-platform Tauri builds, installed size, application memory, and comparable startup timing remain acceptance gates.

## Product-experience implementation evidence

| Check | Observed result | Limit |
|---|---|---|
| Windows toolchain | Rust stable 1.100.1, Cargo 1.100.1, MSVC, and WebView2 detected on 2026-12-02. `cargo check` and three Tauri boundary unit tests passed. | Windows x64 only. |
| Shared React Web build | Production build passed with 2,309 modules. The Web main entry is 118.28 kB; the desktop-relative main entry is 118.45 kB. React runtime is 181.69 kB, UI runtime is 179.11 kB, document vendors are 348.80 kB, and locale catalogs are separate chunks. | These are emitted file sizes, not compressed transfer totals for the whole app. |
| Vitest | 24 tests passed across four test files, including platform cleaning, version selection, sponsor configuration, and Web update behavior. | Component coverage is not a substitute for native GUI review. |
| Playwright | Eight scenarios passed in Chromium and eight passed in WebKit, covering cleanup, conversion, DOCX export, themes, responsive layout, twelve locales, Arabic RTL, sponsorship, update handling, and pending AI integration. | The Windows executor kept the Playwright parent process alive after all passing scenario output. Firefox cannot launch in this restricted Windows runner because its installer-preferences component cannot open a Windows registry key. |
| Python regression | The existing full suite passed with the 90% gate retained and 91.50% cleaner and math coverage. | This coverage scope does not measure React or Tauri code. |
| Python sidecar | Windows x64 one-file sidecar is 34,771,538 bytes. Five protocol integration tests passed, including text and DOCX import/export. | The `.doc` LibreOffice bridge was not exercised in this sidecar run. |
| Tauri Release executable | A 13,362,176-byte Release executable compiled. Windows UI Automation launched it, entered text, invoked the packaged Python Sidecar, confirmed the cleaned result in the WebView, and captured actual light and dark screenshots. | Tauri development mode, native file dialogs, and MSI/NSIS installation were not validated in the final smoke. |
| Windows installer | MSI reached WiX `light.exe` and failed because Windows Installer service access is unavailable. NSIS reached `makensis.exe` and failed with Windows loader error 623. | No installer artifact was produced by this runner. A portable internal ZIP was prepared separately. |
| macOS and Linux | CI jobs are configured for native builds. No workflow run was available from this unpushed branch. | Cross-platform build and runtime status remain unverified. |

These results validate a Windows compilation path and the shared browser application. They do not establish release cutover, cross-platform parity, installer readiness, Tauri-versus-PySide6 performance improvement, or a successful signed update path.
