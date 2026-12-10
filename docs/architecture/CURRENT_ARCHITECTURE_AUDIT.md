# Current Architecture Audit

> **Status note (2026-12):** This audit describes the v2.5.5-r1 baseline and is kept
> as a migration record. The shipped v3.0.0 architecture is documented in
> [ARCHITECTURE.md](../ARCHITECTURE.md).

**Audit baseline** `35ac288e037f76d446a0372d8d6b6a449b771707` (`v2.5.5-r1`)

**Audit date** 2026-12-01

The current product has a mature Python desktop application and a separate browser implementation. Both already provide useful production behavior. The migration should replace the presentation layer in stages and keep the existing engines and release controls available until measured parity is reached.

## Desktop application

The entry point is `src/cleantext_studio/main.py`. It creates a PySide6 `QApplication` and `MainWindow`. `src/cleantext_studio/app.py` owns navigation, cleanup, result rendering, AI provider dialogs, conversion, settings, themes, keyboard shortcuts, and application lifecycle. Reusable controls and SVG icon paths live in `src/cleantext_studio/ui/workspace.py`. Theme palettes and Qt styles live in `src/cleantext_studio/theme.py` and `src/cleantext_studio/ui_theme/tokens.py`.

The design system is partly centralized, but `MainWindow` still contains most page construction and state transitions. This makes a React UI reasonable, provided the migration also moves platform operations behind adapters and does not port text algorithms into the view layer.

## Python processing core

`cleantext_studio.cleaners.clean_text` calls the deterministic cleaning pipeline in `cleaners/pipeline.py`. `DocumentConverter` in `converters/engine.py` handles Markdown, TXT, DOCX, and legacy binary DOC through a LibreOffice bridge. The document AST, table handling, formula parser, importers, and exporters are separate modules. Existing tests cover those modules and must remain the source of truth during the UI migration.

These modules are suitable for reuse from a packaged Python process. They should remain independent of PySide6 so the desktop engine bundle can omit the Qt UI runtime. The existing `cleantext-studio.spec` packages the whole desktop application and is not yet a slim engine-sidecar recipe.

## Browser application

`web/index.html` defines the workspace DOM. `web/src/main.ts` wires navigation, editing, settings, language switching, import, export, and status state. `web/src/conversion.ts`, `document-html.ts`, `docx-export.ts`, `zip-safety.ts`, and `worker.ts` implement browser-local conversion and sanitation. `web/src/appearance.ts` implements system, light, and dark themes. `web/src/web-locales.json` and `web/src/i18n.ts` expose twelve interface locales.

The Web app already has a responsive layout, local file processing, accessibility labels, RTL handling, Vitest, and Playwright coverage. It has no React renderer or package that can share components with the desktop application. Its processing behavior differs where browser APIs and feature availability differ, including legacy DOC and Word-specific document handling.

## AI and credentials

The baseline includes `LLMProvider`, OpenAI and Anthropic providers, `ProviderConfigStore`, and a `CredentialStore` backed by keyring with session-only fallback. Provider metadata is stored separately from API keys. Network calls and document optimization currently originate in the Python desktop process.

The independent `feature/v3.0.0-intelligence` worktree has uncommitted Phase 1 work for local models, providers, prompt templates, and web AI modules. This audit only inspected its file/status surface. The implementation itself has not been reviewed or validated here. The frontend integration should rely on an agreed contract and must not infer that branch's APIs from filenames.

## Shared state, themes, and localization

Desktop state is primarily owned by `MainWindow`, `DocumentSession`, `QSettings`, provider stores, and widget state. Browser state is a module-level `WorkspaceState` plus browser storage. The two interfaces currently have independent component trees and independent platform-state lifecycles.

Both platforms already support light, dark, and system appearance. Python translations are JSON dictionaries under `src/cleantext_studio/i18n/translations`; the Web locale arrays live in `web/src/web-locales.json` with a mapping layer in `web/src/i18n.ts`. These parallel formats can drift. The target should keep one authoritative message catalog and generate validated platform bundles, with an RTL test for Arabic.

## Release and update system

The repository uses `src/cleantext_studio/version.py`, `web/package.json`, `cleantext-studio.spec`, `installer.iss`, `scripts/package_posix.py`, and GitHub Actions workflows. Desktop packaging currently uses PyInstaller and platform-native packaging steps. Release assets include SHA256 sums, an SBOM, and a build manifest. The provenance generator currently records Windows artifacts as unsigned and macOS as unsigned with notarization unconfigured. The Web site is deployed from a tagged release through `pages.yml`.

The target desktop framework changes the application executable, installer formats, signing artifacts, update manifests, and platform build prerequisites. It should not replace the current release workflow until Windows, macOS, and Linux candidate assets and their rollback path are rehearsed. Tauri's signed updater requires a private signing key and signed update bundles. The current GitHub release API check and the Tauri artifact updater are distinct features.

## Capability comparison

| Capability | Desktop today | Web today | Migration implication |
|---|---|---|---|
| Text cleanup | Python cleaning pipeline | TypeScript implementation | Keep platform adapters and parity fixtures |
| Markdown, TXT, DOCX | Python document tree and exporters | Browser conversion and DOCX export | Preserve each engine behind one UI contract |
| Legacy `.doc` | Desktop LibreOffice bridge | Not supported | Keep as an explicit desktop capability |
| Formula and table handling | Python AST and OMML support | Browser simplifications are documented | Do not claim parity before fixtures pass |
| AI providers | Python provider and keyring layer | Phase 1 work is in progress | Integrate only after the Phase 1 contract is agreed |
| Offline use | Local Python package | Browser app has no guaranteed offline cache | Define offline behavior per adapter |
| Updates | GitHub release workflow and existing checker work | Website deployment from release tags | Preserve signed distribution and current release gates |
| Locale and theme | 12 locales, system/light/dark | 12 locales, system/light/dark, RTL | Share message source and design tokens |

## Audit limitations

This review inspected the checked-in baseline and current source entry points. The existing product-experience worktree also contained uncommitted UI, token, sponsor, and update work from an interrupted task. Those pre-existing changes were preserved and are outside the baseline commit described here. It did not benchmark clean startup or memory on comparable release binaries. It did not validate the uncommitted Phase 1 behavior. No cross-platform Tauri build was possible in this environment because Rust and Cargo are absent. The React spike records only the checks actually executed.
