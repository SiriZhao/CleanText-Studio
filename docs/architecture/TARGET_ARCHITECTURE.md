# Target Architecture

## Runtime shape

```text
React + TypeScript UI
        |
        +-- Browser adapter ---------------- Web worker / browser APIs
        |
        +-- Tauri adapter ------------------ scoped shell sidecar API
                                                |
                                      PyInstaller engine process
                                                |
               clean_text / DocumentConverter / formula and DOCX modules
```

The Web and Desktop packages use the same React routes, design system, locale catalog, editor components, and user-facing state model. A `PlatformAdapter` selects capabilities and processing implementations. It reports unavailable features directly rather than rendering fake controls.

## Frontend packages

```text
frontend/
  app/              route composition and platform bootstrap
  components/       owned CleanText controls built on accessible primitives
  features/         cleaner, converter, AI writing, prompts, settings, about
  design-system/    tokens, themes, icon rules, typography, motion policy
  i18n/             source catalogs, formatters, RTL utilities
  adapters/         web, tauri, storage, clipboard, notifications, updates
  contracts/        versioned requests, events, errors, capabilities
```

The repository may place this structure inside the existing `web/` package if that avoids a duplicate workspace. The spike keeps its own package folder only to make the comparison reversible.

## Processing ownership

Python owns deterministic document cleaning, semantic document conversion, formula parsing and OMML, DOCX import/export, legacy DOC through LibreOffice, existing AI provider implementations, and local model lifecycle work owned by Phase 1. React owns interaction, editor state, previews, validation messages, and platform-neutral presentation.

The browser adapter retains browser-supported conversion modules and Web Workers. The Tauri adapter sends operations to the Python engine. Both adapters implement the same typed UI contract and share parity fixtures where output semantics are expected to match. Desktop-only functionality is represented as a capability with a localized reason when unavailable.

## Python engine contract

The initial protocol uses one UTF-8 JSON object per line on stdin and one UTF-8 JSON object per line on stdout. Every request and response includes `protocolVersion` and `requestId`.

| Request field | Meaning |
|---|---|
| `protocolVersion` | Protocol major version, initially `1` |
| `requestId` | Random per-request ID used for correlation |
| `operation` | `health`, `clean`, `convert`, `ai.optimize`, `prompt.render`, or `model.*` after that feature is agreed |
| `payload` | Operation schema with bounded strings and explicit formats |
| `cancellationId` | Optional ID for a later cancellation event |

Responses contain `ok`, `result` or a typed `error`, and optional progress metadata. Progress is a separate event frame with `event: "progress"`. Error codes include `invalid_request`, `unsupported_operation`, `invalid_format`, `engine_failure`, `cancelled`, and `resource_limit`. The process must never emit diagnostic text to stdout.

The prototype implements only `health` and `clean`. It establishes transport behavior, not a complete AI or conversion contract. Phase 1 should review operation names and payloads before their interfaces are treated as stable.

## Security and lifecycle

- Bundle a purpose-built engine sidecar that imports processing modules and excludes PySide6, WebEngine, development tools, and unused providers where feasible.
- Keep shell plugin permissions out of the WebView. A fixed Rust command starts the bundled sidecar and relays only validated protocol frames.
- Validate the operation, schema version, maximum frame size, format enum, and request correlation in both processes.
- Keep user content in process memory. Never include it in logs or updater requests.
- Store provider credentials through the existing OS credential store adapter. Keep secrets out of React state persistence and sidecar arguments.
- Terminate the child on application shutdown and reject pending requests on unexpected child exit. Support cancellation and bounded restart policy.
- Keep release metadata checks separate from signed artifact updates. Never execute an unsigned or unverified artifact.

## State management

Use React component state for local editor contents and UI controls. Use a small request coordinator for task IDs, progress, errors, and cancellation. Persist only user preferences and explicitly chosen workspace layout. Adopt Zustand only if model downloads, multi-document queues, or simultaneous jobs create shared cross-route state that is difficult to reason about with the simpler approach.

## Localization and themes

Keep one authoritative locale source for twelve existing languages. Generate TypeScript bundles and desktop translation validation inputs from that source. Use typed keys, placeholder validation, untranslated-key checks, pluralization, locale-aware counts, `dir="rtl"`, and Arabic layout tests. Share semantic tokens across CSS and Qt during the overlap period. The React application supports Light, Dark, and System with separate palettes and reduced-motion behavior.

## Release topology

The Web site remains a static Vite artifact deployed from approved release tags. The desktop package contains the Tauri shell and target-specific sidecar. Windows, macOS, and Linux builds run on native or approved platform runners. Build manifests continue to record commit, version, platform, architecture, and component versions. Signed Tauri updater artifacts are introduced only after signing-key custody and public-release rehearsal are approved.
