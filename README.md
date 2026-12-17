<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>A local-first, open-source workspace for text, documents, AI writing, and prompt engineering.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/SiriZhao/CleanText-Studio" alt="MIT license"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Open the Web workspace</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Download for desktop</a> · <a href="docs/USER_GUIDE.md">User guide</a></p>

<!-- release:begin -->
**CleanText Studio v3.1.0-rc.1 candidate**

Recover tables and export supported equations as editable Word objects. The source build adds a shared Rust/WASM scanner, a CLI and a local MCP server. Downloads below are for v3.0.0.

[CLI / MCP](docs/AUTOMATION.md) · [Showcase](docs/showcase.md) · [Rust / WASM](docs/architecture/structure-core.md)

**CleanText Studio 3.0.0** · [v3.0.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) · [Latest release](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->

![The v3.0.0 Text cleanup workspace with source text and a structured document preview](assets/screenshots/current/v3-cleanup-light.png)

CleanText Studio turns pasted text and working documents into clean, structured Markdown, TXT, and Word files — and then keeps going where a plain cleaner stops. Five connected workspaces run on your device: **Text cleanup** with rule control and side-by-side review, **File conversion** that preserves Word tables and equations, **AI Writing** with proofreading, polishing, rewriting, and diff-based review, **Prompt Studio** for building, testing, and versioning structured prompts, and **Settings & About** for models, providers, languages, themes, storage, and updates.

Cloud requests happen only when you configure your own provider and confirm each send. The core workflows need no account, no API key, and no model download.

[**TRY IT IN THE BROWSER**](https://sirizhao.github.io/CleanText-Studio/) · [**DOWNLOAD THE DESKTOP APP**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Read the user guide](docs/USER_GUIDE.md)

If CleanText Studio helps with your work, [give the project a star](https://github.com/SiriZhao/CleanText-Studio) so others can find it.

<!-- topic:toc -->

## On this page

[What's new](#whats-new-in-v300) · [Core workspaces](#core-workspaces) · [Product tour](#product-tour) · [Desktop vs Web](#desktop-vs-web) · [Download & install](#download--install) · [Quick start](#quick-start) · [Privacy](#privacy-and-local-first) · [Architecture](#architecture) · [Quality](#quality--engineering) · [FAQ](#frequently-asked-questions) · [Contribute](#contribute) · [Developers](#for-developers)

<!-- topic:whats-new -->

## What's new in v3.0.0

v3.0.0 builds the AI writing and prompt-engineering product onto the workspace shell introduced in 2.5.5. Verified additions:

- **AI Writing** — proofread, polish, shorten, expand, rewrite in a style, translate, and custom instructions with per-tool controls, content protections, selection-only processing, and Diff review before changes reach your text.
- **Prompt Studio** — a structured prompt workbench: 90 built-in templates in nine categories, sections and variables, attachments with selected ranges, token budgeting, static review, assertions, second-model comparison, revisions, and asset import/export.
- **Local model management** — hardware-aware recommendations, Qwen3.5-2B and Qwen3.5-4B GGUF downloads with pinned SHA-256 verification, progress and cancel, a selectable storage directory, and inference through the bundled llama.cpp runtime.
- **Cloud providers, BYOK** — OpenAI, DeepSeek, Anthropic, Gemini, and any OpenAI-compatible endpoint. Keys live in the operating-system credential store or the current session, never in settings files.
- **One switch for all network access** — turning the network setting off stops model downloads and every cloud request.
- **Update channels** — stable and beta checks against GitHub Releases with the matching platform asset and checksum.
- **A lighter workspace shell** — the shared thin width separator across resizable panes, drafts preserved when switching workspaces, and Prompt Studio persistence that survives reinstall (verified in the Windows acceptance evidence).
- **Three-platform release** — Windows x64 Setup, macOS arm64 DMG, and Linux x86_64 DEB with an offline Web ZIP, each carrying a build manifest and covered by native install/launch/upgrade/uninstall acceptance in CI.

<!-- topic:why -->

## Why this shape

Text copied from a browser, chat, or AI tool arrives with broken line wraps, stray Markdown marks, and inconsistent lists. In Word, a heading, table cell, or equation is more than a sequence of characters, and a plain find-and-replace cannot reliably tell useful structure from formatting noise. CleanText Studio models the document instead: headings, lists, tables, links, code, and supported formulas stay visible in Preview, survive conversion where the format allows, and reach export as native Word tables and editable OMML equations.

The same structure-first view carries into AI work. Writing requests show what will be sent and return results as reviewable diffs. Prompts are assembled from sections, variables, and selected context with a token budget you can see. Nothing leaves the device unless you configure a provider and confirm the request.

<!-- topic:features -->

## Core workspaces

### Text cleanup

Choose how Markdown marks, emoji, fragmented action labels, standalone URLs, paragraph breaks, and math are handled. Compare source and result in text or structured preview, then copy or export TXT, Markdown, or DOCX. `Ctrl + Enter` runs processing. Cleanup is deterministic and needs no AI service.

### File conversion

Markdown, TXT, and DOCX convert in every direction on both clients. Desktop adds the file queue, legacy binary `.doc` through a local LibreOffice bridge, native Word tables with supported merged cells, and recognized LaTeX-like or OMML equations exported as editable Word equations. Diagnostics flag content that may need review; conversion never promises pixel-identical layout. Details in the [conversion guide](docs/DOCUMENT_CONVERSION.md).

### AI Writing

- **Tools:** Proofread, Polish, Shorten, Expand, Rewrite in a style, Translate, language fixes, and a custom instruction. Advanced controls set intensity, audience, goal, length, and output structure per tool.
- **Protections:** headings, lists, Markdown, tables, and names can be pinned so a rewrite does not flatten them.
- **Selection-first:** enable *Process selected text* to send only what you highlighted; the request preview shows provider, model, and size before you confirm.
- **Review, don't overwrite:** results land in a separate Result pane with Compare and Diff views; accept or reject changes, apply them to the source, or export.
- **State that holds:** drafts persist when you switch workspaces; Focus mode and the shared lightweight separator keep long sessions readable.
- **Web vs desktop:** editing, organizing, and exporting run in the browser; model setup and inference are desktop features.

### Prompt Studio

- **Asset library:** prompts, templates, projects, profiles, policies, tests, and workflows with search, favorites, sorting, import, and asset-pack export.
- **Structured building:** start from an objective and let the quick builder lay down Objective, Workflow, Requirements, and Acceptance Criteria sections; 13 variable types fill the placeholders at assembly time.
- **90 built-in templates in nine categories:** coding (implement a feature, fix a bug, architecture and refactors, API changes, database migrations, code review, security review), academic, research, assistant, image-generation instructions, multi-step workflows, token optimization, configuration, and custom.
- **Context that fits:** attach files with selected ranges and summaries, pull project context, and apply delegate profiles, policies, and workflow nodes.
- **Budget and optimize:** live token estimates against a per-prompt budget, with deterministic optimization passes.
- **Test before you ship:** static review with findings and one-click fixes, assertion rules (`contains:`, `json`, `maxLength:`), test inputs, second-model comparison, and temperature for model runs.
- **Versioned work:** save a version, restore it, and inspect field-level differences.
- **Honest scope:** templates prepare prompts for use with Codex, Claude Code, or other agents. CleanText Studio does not call, control, or officially integrate with them.

### Settings & model management

- **Appearance:** system, light, or dark theme; twelve interface languages including right-to-left Arabic.
- **AI & models:** hardware summary and recommended tier; Qwen3.5-2B (about 1.4 GB) and Qwen3.5-4B (about 3.0 GB) Q4_K_M GGUF downloads with progress, cancel, and SHA-256 verification; selectable model directory; default model choice.
- **Providers:** bring-your-own-key setup for OpenAI, DeepSeek, Anthropic, Gemini, and OpenAI-compatible endpoints, with per-provider default base URLs and restore-defaults.
- **Privacy:** one network switch governing model downloads and all cloud requests, plus data-boundary notes.
- **Storage:** workspace backup export and import, cache clearing.
- **About & updates:** version, release notes, update channel (stable/beta), and manual check.

<!-- topic:showcase -->

## Product tour

Captures from the shipped v3.0.0 workspace (Web build; the desktop app uses the same interface).

| AI Writing | Prompt Studio |
| --- | --- |
| ![AI Writing workspace with proofread, polish, shorten, expand, and rewrite tools](assets/screenshots/current/v3-ai-writing.png) | ![Prompt Studio asset library with structured sections, token budget, and temperature](assets/screenshots/current/v3-prompt-studio.png) |

| Model management | Text cleanup, dark theme |
| --- | --- |
| ![Model management with local model downloads and provider settings](assets/screenshots/current/v3-model-settings.png) | ![Text cleanup workspace in dark theme](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>More views: conversion, settings, mobile, right-to-left</summary>

![File conversion workspace with source and document preview](assets/screenshots/current/v3-conversion.png)

![Settings workspace with appearance and language controls](assets/screenshots/current/v3-settings.png)

![Web workspace on a phone viewport](assets/screenshots/current/v3-mobile.png)

![Arabic right-to-left interface on a phone viewport](assets/screenshots/current/v3-arabic-rtl.png)

</details>

<!-- topic:desktop -->
<!-- topic:web -->

## Desktop vs Web

| Capability | Desktop | Web |
| --- | --- | --- |
| Text cleanup with rule controls and preview | Yes | Yes |
| Markdown, TXT, DOCX input and output | Yes | Yes |
| Legacy binary `.doc` | Yes, with local LibreOffice | No |
| Multiple files | File queue | One file at a time |
| Per-file size limit | Depends on system resources | 20 MiB |
| Word tables and merged cells | Native tables and supported merges | Imported structures may be normalized |
| Word equations | Supported OMML stays editable in exports | 3.1 RC supports an OMML subset with text fallback and warnings |
| AI Writing editing, drafts, Diff review, export | Yes | Yes |
| AI Writing model runs | Yes, with your model or provider | No |
| Prompt Studio authoring and deterministic assembly | Yes | Yes |
| Prompt testing with a second model, live inference | Yes | No |
| Local model downloads and management | Yes | No |
| Cloud provider (BYOK) configuration | Yes | No |
| Workspace data | Local app storage, survives reinstall (verified) | Browser storage for this device |
| Clipboard and native file dialogs | Yes | Browser permissions apply |
| Update checks and channels | Yes | Deployed by the maintainer |
| Languages and themes | 12; light, dark, system | 12; light, dark, system |

The Web client is a static app: its worker processes the selected file inside the browser, and the cleanup and conversion workflow does not upload contents. Loading the hosted page still contacts its host, and offline operation is not guaranteed. Choose Web for a quick single-file task; choose desktop for queues, legacy `.doc`, fuller Word fidelity, models, and inference.

<!-- topic:download -->

## Download & install

The [v3.0.0 release](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) ships standard installers only:

| Platform | Asset | Install |
| --- | --- | --- |
| Windows x64 | `CleanText-Studio-v3.0.0-Windows-x64-Setup.exe` | Run Setup; choose per-user or all-users; uninstall from Windows settings |
| macOS Apple Silicon (arm64) | `CleanText-Studio-v3.0.0-macOS-arm64.dmg` | Open the DMG and drag the app to Applications; remove it to uninstall |
| Linux x86_64 (Ubuntu 24.04) | `CleanText-Studio-v3.0.0-Linux-x86_64.deb` | `sudo apt install ./CleanText-Studio-v3.0.0-Linux-x86_64.deb`; remove with your package manager |
| Offline Web archive | `CleanText-Studio-v3.0.0-Web.zip` | Extract and serve the static files locally |

From v3.0.0, desktop distribution no longer includes portable ZIP, macOS ZIP, or Linux tar.gz packages; earlier builds remain in the [release history](https://github.com/SiriZhao/CleanText-Studio/releases). Each package carries a `BUILD_MANIFEST.json` with its exact source commit and tag.

Windows packages are unsigned. The macOS package is ad-hoc signed and not notarized, so the system may show a security warning. Confirm the download came from the official release and verify its checksum; do not disable system protections. On first launch, allow the app to reach the network only if you plan to download a model or use a cloud provider.

Check integrity with `SHA256SUMS.txt` from the same release. On Windows PowerShell:

```powershell
Get-FileHash .\CleanText-Studio-v3.0.0-Windows-x64-Setup.exe -Algorithm SHA256
```

The hash confirms the file matches the published checksum; it is not a code signature. See [release and build guidance](docs/RELEASE.md).

<!-- topic:getting-started -->

## Quick start

### Try it in the browser

1. Open the [CleanText Studio Web workspace](https://sirizhao.github.io/CleanText-Studio/). No account or API key is needed.
2. In the sidebar, choose **Text cleanup** or **File conversion**.
3. Paste text, or open a Markdown, TXT, or DOCX file up to 20 MiB.
4. Run **Clean text** or **Convert document**, inspect the preview and diagnostics, then copy or download.

Bold names are the English interface labels; the app displays twelve languages.

### Clean text copied from an AI tool

Open **Text cleanup**, paste the draft, pick the rules that match its source, and run the cleanup. Check headings, lists, URLs, and formulas in the preview, then copy or export. Keep the original until the export has been reviewed.

### Turn Markdown into an editable Word file

In **File conversion**, add a `.md` file, set the target to DOCX, choose a structure preset, and convert. Review the summary and warnings, export, and open the result in Word; tables and equations are reported by the diagnostics if anything was simplified.

### Proofread with AI Writing

Select text in **AI Writing**, enable *Process selected text*, choose **Proofread**, and run **Generate**. On desktop with a configured model, the request preview shows what will be sent; confirm, then review the result in the Diff view and apply only what you accept.

### Build a prompt in Prompt Studio

Pick a template (for example *Fix a bug* under coding), fill the objective and variables, attach the relevant code range, check the token estimate against the budget, run static review, and export the assembled prompt. Save versions as the prompt evolves.

### Prepare agent workflow context

Use the **Agent-ready Markdown** preset in File conversion to restructure numbered steps while preserving code fences, paths, and instructions, then paste the result into your agent. The preset is deterministic; it does not call or control any agent.

### Set up a model (desktop)

Open **Settings & About → AI & models** to download a local Qwen3.5 model (hardware-aware recommendation included), or **Providers** to add your own OpenAI, DeepSeek, Anthropic, Gemini, or OpenAI-compatible key. The network switch gates both.

<!-- topic:scenarios -->

## Who it helps

| If you are… | A typical task | A useful next step |
| --- | --- | --- |
| New to document tools | Remove awkward copied line breaks | Paste text, inspect the preview, copy the checked result |
| A student | Organize class notes or study material | Preserve headings and lists, then export an editable DOCX |
| A researcher | Move supported equations and tables into Word | Convert on desktop and review formula/table diagnostics |
| Working in an office | Clean meeting notes or reports | Open TXT, Markdown, or DOCX and export after checking structure |
| Writing or publishing | Move a draft between common formats | Compare the document preview before sharing the export |
| Editing with AI | Proofread or rewrite a paragraph safely | Review the Diff and accept changes selectively |
| Prompt engineering | Build and test a reusable task prompt | Run static review and assertions before shipping |
| Using coding agents | Prepare task instructions and project context | Export Agent-ready Markdown and check code and paths |
| Developing software | Organize specifications and repository notes | Keep headings, links, lists, and fenced code readable |
| Running local models | Proofread without sending text out | Download Qwen3.5 on desktop and keep the network switch off |

<!-- topic:conversion -->

## Format matrix

Each supported source converts to the listed targets on the indicated client. Binary `.doc` is a separate, older Word format; it is not another name for DOCX.

| Source | Desktop targets | Web targets | Notes |
| --- | --- | --- | --- |
| Markdown | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Parsed for structured preview and export |
| TXT | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Structure recognition depends on content and preset |
| DOCX | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Browser import can simplify Word-specific objects |
| Binary `.doc` | Markdown, TXT, DOCX with local LibreOffice | Not supported | Requires a separate local LibreOffice installation |

Desktop conversion uses a structured document tree. It can preserve native tables, supported merged cells, and recognized equations; some headers, footers, text boxes, comments, fields, footnotes, images, complex table layouts, or unsupported formulas may not round-trip. No format pair guarantees pixel-identical conversion.

<!-- topic:examples -->

## Worked examples

The deterministic Agent-ready preset reorganizes recognizable numbered steps without rewriting meaning:

```text
1. Project goal
Describe the audience and scope.
2. Constraints
Keep the source files unchanged.
```

```markdown
# Project goal
Describe the audience and scope.
## Constraints
Keep the source files unchanged.
```

A plain action list stays a list. For a supported equation such as `$x^2 + y^2 = z^2$`, the desktop DOCX path may export an editable Word equation; Web output represents formulas as text.

In Prompt Studio, a *Fix a bug* template assembles Objective, Workflow, Requirements, and Acceptance Criteria from your variables, attaches the selected code range, reports the token estimate against the budget, and runs assertions like `contains:reproduction steps` before you ship it.

<!-- topic:privacy -->

## Privacy and local-first

- **Runs on your device by default:** cleanup, structured preview, conversion, deterministic prompt assembly, static review, and exports need no account, key, or network.
- **The browser keeps your file in the browser:** the Web worker processes the selected file locally; the workflow does not upload contents. Loading the hosted page still contacts its host.
- **Network is opt-in and explicit:** the desktop network switch gates model downloads and every cloud request. A provider request shows the selected text, provider, model, and size, and sends only after you confirm.
- **Keys stay in the OS:** API keys go to the operating-system credential store where supported, or live only in the current session. They are never written to settings JSON.
- **What cloud providers keep** follows their terms and privacy policies; sensitive-content scanning is best-effort, so review text before sending.
- **Local models** run inference on your machine; model weights are downloaded separately, verified by pinned SHA-256, and remain under their Apache-2.0 terms.
- **Data lives locally:** desktop workspace data persists in app storage (verified across reinstall), Web data in this browser's storage. No telemetry, no CleanText Studio account.

Read [privacy](docs/PRIVACY.md), [AI data handling](docs/AI_PRIVACY.md), and [API configuration](docs/API_CONFIGURATION.md).

<!-- topic:architecture -->

## Architecture

One React workspace UI runs in both shells. The desktop app embeds it in Tauri 2 and reaches the Python engine through a Rust host and a JSON Lines sidecar. The Web client runs cleanup and supported conversion in TypeScript workers.

```mermaid
flowchart LR
    UI[React workspace UI<br/>TypeScript + Vite] --> SHELL{Runtime shell}
    SHELL -->|desktop| TAURI[Tauri 2 Rust host]
    TAURI -->|JSON Lines| SIDECAR[Python 3.12 sidecar<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|web| WORKERS[Web Workers<br/>browser cleaning and conversion]
    SIDECAR --> MODELS[Local models via llama.cpp<br/>GGUF with pinned SHA-256]
    SIDECAR --> CLOUD[BYOK providers<br/>OpenAI · DeepSeek · Anthropic · Gemini · compatible]
```

```text
web/src/                 React UI, TypeScript workers, localization
web/src-tauri/           Rust/Tauri 2 desktop host
web/src-tauri/python/    JSON Lines bridge to the Python sidecar
src/cleantext_studio/    Python engine: cleaners, document, math, intelligence, llm
evaluation/              deterministic Prompt Studio cases
```

The legacy PySide6 desktop (`python -m cleantext_studio.main`) is the historical v2.x application, kept for core regression coverage. It is not the shipped v3.0.0 desktop entry point.

<!-- topic:quality -->

## Quality & engineering

Numbers below trace to the v3.0.0 release pipeline:

- Python suite passes with 91.5% coverage on the gated engine modules (90% required); 55 Vitest cases; Playwright end-to-end across Chromium, Firefox, and WebKit including mobile viewports.
- Deterministic Prompt Studio evaluation: 152 of 152 cases (`evaluation/intelligence_cases.json`). This measures rule-based behavior, not real-model output quality.
- Twelve translation catalogs with 897 keys, UI-language consistency, user-visible-string audits, frozen cleaning-behavior checks, and dependency security review run in CI.
- Native acceptance on real runners: Windows (fresh install, custom and spaced paths, protected-path recovery, upgrade from a checksum-verified 2.5.5 payload, launch and smoke, uninstall, reinstall, IndexedDB persistence), macOS arm64 (DMG install, architecture checks, smoke, data retention), Ubuntu 24.04 (DEB install, smoke, data retention). Evidence JSONs ship with the release.
- Every release asset carries a `BUILD_MANIFEST.json` (commit, tag, host, dirty state), and `SHA256SUMS.txt` covers the full asset set; the Web archive includes a CycloneDX SBOM.

Coverage and deterministic evaluation are gates on the tested surfaces, not a claim about overall product quality or model behavior.

<!-- topic:faq -->

## Frequently asked questions

**Is CleanText Studio free, and do I need an account?**

The project is MIT-licensed. Neither the Web workspace nor the desktop app requires a CleanText Studio account.

**Do I need AI or an API key to clean or convert text?**

No. Cleanup, conversion, preview, and deterministic prompt assembly work without any model or key.

**What can I run locally without sending text anywhere?**

All cleanup and conversion, AI Writing editing and review flows, and — on desktop with a downloaded Qwen3.5 model — proofreading, polishing, rewriting, and prompt runs, with the network switch off.

**Which cloud providers are supported?**

OpenAI, DeepSeek, Anthropic, Gemini, and any OpenAI-compatible endpoint, each with your own key (BYOK). The project does not supply keys or absorb provider charges.

**Do local models need a GPU?**

The bundled Qwen3.5-2B/4B Q4_K_M GGUF models run on CPU through llama.cpp; Settings shows detected hardware and recommends a tier. Other model files are not managed by the app.

**Are my files uploaded?**

No. Cleanup and conversion run locally on both clients. Only a confirmed AI request sends the selected text to your configured provider.

**Can it convert Word files and equations?**

DOCX is supported on both clients with different fidelity. Desktop can preserve supported structure and export recognized equations as editable Word equations; Web may simplify Word objects and emits formula text. Binary `.doc` requires desktop and local LibreOffice.

**Why does an exported Word document look different?**

Word can contain layout and objects that Markdown or the converter cannot represent. Review diagnostics and the [format notes](docs/DOCUMENT_CONVERSION.md), then check the export in a DOCX editor.

**Why does my system warn about an installer?**

Windows packages are unsigned; the macOS package is ad-hoc signed and not notarized. Download from the official release, verify the checksum, and follow the operating system's guidance without disabling protections.

**How do I change language or theme, and get updates?**

**Settings & About** holds theme (system/light/dark) and twelve languages. Desktop update checks follow the stable or beta channel and link the matching asset with its checksum.

<!-- topic:contribute -->

## Contribute

You do not need to write code to help. Try a workflow, share a real use case, report a reproducible issue, or flag a translation that sounds unnatural — documentation and localization are contributions too.

1. Check [existing issues](https://github.com/SiriZhao/CleanText-Studio/issues) and pull requests; discuss a larger change before starting it.
2. For bugs, include the app version, operating system, reproduction steps, and expected versus actual result in a [bug report](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml).
3. Translation improvements follow the [translation guide](docs/TRANSLATION_GUIDE.md) and [glossary](docs/TRANSLATION_GLOSSARY.md); keep product names, formats, commands, and URLs unchanged.
4. Developers can fork, branch, add tests, and open a pull request; read [CONTRIBUTING.md](CONTRIBUTING.md) and the [development guide](docs/DEVELOPMENT.md).

Do not attach private documents, API keys, personal information, or unredacted logs to public issues. Report security vulnerabilities privately through [SECURITY.md](SECURITY.md). A [GitHub star](https://github.com/SiriZhao/CleanText-Studio) helps others discover the project.

<!-- topic:developer -->

## For developers

The shipped desktop app is Tauri 2 (Rust) hosting the React/TypeScript workspace with a Python 3.12 sidecar over JSON Lines. Node.js 24.14.0 and Rust stable are pinned by CI.

Web development, from `web/`:

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # Vite dev server, web mode
npm run typecheck && npm test && npm run build
npm run e2e        # Playwright, Chromium/Firefox/WebKit
```

Desktop development, from the repository root first, then `web/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
cd web
python src-tauri/build_sidecar.py   # native build for your OS
npm run tauri:dev                    # run the desktop app
npm run tauri:build                  # package installers
```

Windows desktop builds use WebView2 and MSVC; the installer needs Inno Setup. Core checks are `ruff check .`, `mypy src`, and `python -m pytest`; CI adds localization, frozen-cleanup, conversion-regression, dependency-security, and platform packaging gates. The legacy PySide6 app (`python -m cleantext_studio.main`) remains available for core regression work, not as the v3.0.0 product entry.

<!-- topic:limitations -->

## Known limits

- Structure-aware conversion does not guarantee lossless or pixel-identical round-tripping; review diagnostics and open important exports in the target application.
- Web processes one file at a time with a 20 MiB limit, without `.doc`, model management, or inference.
- Web DOCX import may simplify Word objects; formula output is text, not editable OMML.
- Desktop `.doc` conversion requires a local LibreOffice installation.
- Only supported formulas parse into editable Word equations; malformed or unsupported expressions need review.
- Local inference covers the bundled Qwen3.5-2B/4B GGUF models through the pinned llama.cpp runtime; other model files are not managed.
- Cloud requests depend on your provider's availability, terms, and charges.
- Windows packages are unsigned; the macOS package is ad-hoc signed and not notarized.
- The deterministic Prompt Studio evaluation measures rule-based behavior, not real-model output quality.

<!-- topic:license -->

## Project information

CleanText Studio is distributed under the [MIT License](LICENSE). See the [changelog](CHANGELOG.md) for project history, [security policy](SECURITY.md) for vulnerability reports, [third-party licenses](THIRD_PARTY_LICENSES.md) and [notices](THIRD_PARTY_NOTICES.md) for dependency attribution, and [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases) for published builds. Model weights are Apache-2.0 licensed and downloaded separately. Maintainer: SiriZhao. Focused bug reports, documentation improvements, and localization contributions are welcome.
