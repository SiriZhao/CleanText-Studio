<p align="center"><img src="assets/logo/cleantext-studio.png" width="72" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Clean copied text, turn Markdown into editable Word documents and review AI edits locally.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-see%20LICENSE-blue.svg" alt="MIT license"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/"><strong>Open the Web workspace</strong></a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>Download for desktop</strong></a> · <a href="#quick-start">Quick start</a> · <a href="#cli--mcp">CLI &amp; MCP</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>Stable downloads · v3.5.0</strong></a> · <a href="docs/README.md">Guides &amp; examples</a> · <a href="docs/release/v3.5.1.en.md"><strong>Coming in v3.5.1</strong></a></p>

<!-- topic:product -->

Paste a chat reply or open a Markdown, TXT or DOCX file. Compare the original with a structured preview, keep the tables and equations you need, then copy the result or export a file. Cleanup and conversion run on your device without an account, API key or model.

![The v3.5.0 Text cleanup workspace with source text and a structured document preview](assets/screenshots/current/v3-cleanup-light.png)

<!-- topic:toc -->

## On this page

[What's new](#whats-new-in-v350) · [Try a table with a missing divider](#try-a-table-with-a-missing-divider) · [Core workspaces](#core-workspaces) · [Product tour](#product-tour) · [Desktop vs Web](#desktop-vs-web) · [Download & install](#download--install) · [Quick start](#quick-start) · [CLI & MCP](#cli--mcp) · [Privacy](#privacy-and-local-first) · [Architecture](#architecture) · [Quality](#quality--engineering) · [FAQ](#frequently-asked-questions) · [Contribute](#contribute) · [Developers](#for-developers)

<!-- topic:whats-new -->

**[Coming in v3.5.1](docs/release/v3.5.1.en.md)** · Keep measurements in the sentence when exporting to Word.

## What's new in v3.5.0

- The shared Rust table parser recovers missing dividers in supported tables and keeps pipes inside code and equations. Word export preserves more merged cells, links and formatting.
- **AI Writing** lets you focus on one pane or review changes side by side. **Prompt Studio** opens with a task and a choice of templates. Variables and review tools open when you need them.
- Use `cts` for batch conversion or connect `cts-mcp` to a local client. Both use the same document engine as the desktop app.

[v3.5.0 · EN](docs/release/v3.5.0.en.md) · [v3.5.0 · 中文](release-notes.md) · [Changelog](CHANGELOG.md) · [User guide (中文)](docs/USER_GUIDE.md)

<!-- topic:why -->

## Try a table with a missing divider

Open [field-notes.md](evaluation/showcase/field-notes.md?plain=1) in File conversion and export it as DOCX. Compare it with [the example Word document](reports/showcase/automation/direct.docx?raw=1). The table has three rows and three columns. The code `a|b` stays in one cell, and you can edit the two equations in the table and the sum below it.

[Web · DOCX](reports/showcase/web-field-notes.docx?raw=1) · [Desktop · DOCX](reports/showcase/desktop/desktop.docx?raw=1) · [MCP · DOCX](reports/showcase/automation/agent.docx?raw=1) · [Markdown](reports/showcase/web-field-notes.md?plain=1)

<!-- topic:features -->

## Core workspaces

### Text cleanup

Choose how Markdown marks, emoji, fragmented action labels, standalone URLs, paragraph breaks, and math are handled. Compare source and result in text or structured preview, then copy or export TXT, Markdown, or DOCX. `Ctrl + Enter` runs processing. Cleanup is deterministic and needs no AI service.

### File conversion

Queue up to 100 files in either client and switch between drafts. Convert Markdown, TXT and DOCX, then check the preview and any warnings. For legacy `.doc` files, use the desktop app with LibreOffice installed. [Markdown ↔ DOCX](docs/DOCUMENT_CONVERSION.md)

### AI Writing

- **Tools:** Proofread, Polish, Shorten, Expand, Rewrite in a style, Translate, language fixes, and a custom instruction. Advanced controls set intensity, audience, goal, length, and output structure per tool.
- **Protections:** headings, lists, Markdown, tables, and names can be pinned so a rewrite does not flatten them.
- **Selection-first:** enable *Process selected text* to send only what you highlighted; the request preview shows provider, model, and size before you confirm.
- **Review changes** in the Result pane. Use Compare and Diff to accept or reject individual edits, apply them to the source or export the result.
- **State that holds:** drafts persist when you switch workspaces; Focus mode and the shared lightweight separator keep long sessions readable.
- You can edit, organize and export in the browser. Use the **desktop app** to set up and run models.

### Prompt Studio

- **Asset library:** prompts, templates, projects, profiles, policies, tests, and workflows with search, favorites, sorting, import, and asset-pack export.
- **Structured building:** start from an objective and let the quick builder lay down Objective, Workflow, Requirements, and Acceptance Criteria sections; 13 variable types fill the placeholders at assembly time.
- **90 built-in templates across 9 categories**

  Coding agents (24) · General AI (8) · Deep research (10) · Academic research (10) · Multi-agent workflows (10) · Image creation (8) · Token and context optimization (7) · Agent configuration and skills (9) · Custom templates (4).

  Use the coding templates to plan a feature, debug a problem or review an API change.
- **Add context** by attaching selected file ranges or summaries. You can also include project context and apply delegate profiles, policies and workflow nodes.
- **Budget and optimize:** live token estimates against a per-prompt budget, with deterministic optimization passes.
- **Test before you ship:** static review with findings and one-click fixes, assertion rules (`contains:`, `json`, `maxLength:`), test inputs, second-model comparison, and temperature for model runs.
- **Versioned work:** save a version, restore it, and inspect field-level differences.
- **Agent templates** prepare prompts that you can copy into Codex, Claude Code or another agent. CleanText Studio does not call or control these tools.

### Settings & model management

- **Appearance:** system, light, or dark theme; twelve interface languages including right-to-left Arabic.
- **AI & models:** On desktop, download Qwen3.5-2B or Qwen3.5-4B (GGUF) and the llama.cpp runtime separately. You can run them on the CPU. Settings recommends a model for your hardware.
- **Providers:** bring-your-own-key setup for OpenAI, DeepSeek, Anthropic, Gemini, and OpenAI-compatible endpoints, with per-provider default base URLs and restore-defaults.
- The desktop AI network setting controls model and runtime downloads and cloud requests. Update checks have their own setting.
- **Storage:** workspace backup export and import, cache clearing.
- **About & updates:** version, release notes, update channel (stable/beta), and manual check.

<!-- topic:showcase -->

## Product tour

Web workspace in English. The desktop app shares the same interface.

| AI Writing | Prompt Studio |
| --- | --- |
| ![AI Writing workspace with proofread, polish, shorten, expand, and rewrite tools](assets/screenshots/current/v3-ai-writing.png) | ![Prompt Studio with a task, sections and a saved version](assets/screenshots/current/v3-prompt-studio.png) |

| Review a paragraph in AI Writing | Text cleanup, dark theme |
| --- | --- |
| ![Reviewing word-level changes in AI Writing](assets/screenshots/current/v3-ai-writing-dark.png) | ![Text cleanup workspace in dark theme](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>More views: conversion, settings, mobile, right-to-left</summary>

![File conversion workspace with source and document preview](assets/screenshots/current/v3-conversion.png)

![Settings workspace with appearance and language controls](assets/screenshots/current/v3-settings.png)

![Web settings explain which model features require the desktop app](assets/screenshots/current/v3-model-settings.png)

![CleanText Studio · v3.5.0](assets/screenshots/current/v3-about.png)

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
| Multiple files | File queue (100) | File queue (100) |
| Per-file size limit | 20 MiB | 20 MiB |
| Word tables and merged cells | Native tables and supported merges | Imported structures may be normalized |
| Word equations | Supported OMML stays editable in exports | Supported OMML is editable. Other expressions fall back to text with a warning. |
| AI Writing editing, drafts, Diff review, export | Yes | Yes |
| AI Writing model runs | Yes, with your model or provider | No |
| Prompt Studio authoring and deterministic assembly | Yes | Yes |
| Prompt testing with a second model, live inference | Yes | No |
| Local model downloads and management | Yes | No |
| Cloud provider (BYOK) configuration | Yes | No |
| Workspace data | Local app storage, survives reinstall (verified) | Browser storage for this device |
| Clipboard and native file dialogs | Yes | Browser permissions apply |
| Update checks and channels | GitHub Releases · stable / beta | `version.json` |
| Languages and themes | 12; light, dark, system | 12; light, dark, system |

The browser processes files locally, up to 20 MiB each. You can edit drafts, compare revisions and assemble prompts there. Use the desktop app to run a local model or send a confirmed request to your own provider.

<!-- topic:download -->

## Download & install

<!-- release:begin -->
**CleanText Studio 3.5.0** · [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [Latest release](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

| Platform | Asset | Install |
| --- | --- | --- |
| Windows x64 | [`CleanText-Studio-v3.5.0-Windows-x64-Setup.exe`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Windows-x64-Setup.exe) | Run Setup; choose per-user or all-users; uninstall from Windows settings |
| macOS Apple Silicon (arm64) | [`CleanText-Studio-v3.5.0-macOS-arm64.dmg`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-macOS-arm64.dmg) | Open the DMG and drag the app to Applications; remove it to uninstall |
| Linux x86_64 (Ubuntu 24.04) | [`CleanText-Studio-v3.5.0-Linux-x86_64.deb`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Linux-x86_64.deb) | `sudo apt install ./CleanText-Studio-v3.5.0-Linux-x86_64.deb`; remove with your package manager |
| Offline Web archive | [`CleanText-Studio-v3.5.0-Web.zip`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Web.zip) | Extract the ZIP and serve the files over HTTP at `/CleanText-Studio/`. |

**Python 3.12 · CLI & MCP**

[Windows x64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-win_amd64.whl) · [macOS 15+ arm64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-macosx_15_0_arm64.whl) · [Linux x86_64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-linux_x86_64.whl)

Windows packages are unsigned. The macOS package is ad-hoc signed and not notarized, so the system may show a security warning. Confirm the download came from the official release and verify its checksum; do not disable system protections. On first launch, allow the app to reach the network only if you plan to download a model or use a cloud provider.

Check integrity with [`SHA256SUMS.txt`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/SHA256SUMS.txt) from the same release. On Windows PowerShell:

```powershell
Get-FileHash .\CleanText-Studio-v3.5.0-Windows-x64-Setup.exe -Algorithm SHA256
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

### Review a paragraph in AI Writing

Send a selected paragraph to AI Writing. In a browser, choose **Revise from source** and edit the result. On desktop, you can also select **Proofread** and generate a revision. In **Diff**, accept individual changes before applying them to the source.

### Build a prompt in Prompt Studio

Describe a task, pick a template and create a prompt. Check the assembled text in **Preview**, then run **Review**. Save a snapshot with `Ctrl+S` or `⌘S` and compare or restore it under **Versions**.

### Prepare agent workflow context

Use the **Agent-ready Markdown** preset in File conversion to restructure numbered steps while preserving code fences, paths, and instructions, then paste the result into your agent. The preset is deterministic; it does not call or control any agent.

### Set up a model (desktop)

Open **Settings & About → AI & models** to download a local Qwen3.5 model (hardware-aware recommendation included), or **Providers** to add your own OpenAI, DeepSeek, Anthropic, Gemini, or OpenAI-compatible key. The network switch gates both.

### CLI & MCP

Install the wheel for your platform in a Python 3.12 virtual environment. Add the `mcp` extra for the local server. Desktop installers do not put these commands on your PATH. Run the example from the repository root with a new output filename.

```sh
cts inspect evaluation/showcase/field-notes.md
cts convert evaluation/showcase/field-notes.md -o notes.docx
cts inspect notes.docx
```

[`cts` · `cts-mcp`](docs/AUTOMATION.md) · [`field-notes.md`](evaluation/showcase/field-notes.md) · [`showcase_automation.py`](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/scripts/showcase_automation.py)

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
| Running local models | Proofread without sending text out | Run Qwen3.5 locally after downloading the model and runtime |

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

In Prompt Studio, a *Fix a bug* template assembles Objective, Workflow, Requirements, and Acceptance Criteria from your variables, attaches the selected code range, reports the token estimate against the budget, and runs assertions like `contains:reproduction steps` before you ship it.

<!-- topic:privacy -->

## Privacy and local-first

- **Runs on your device by default:** cleanup, structured preview, conversion, deterministic prompt assembly, static review, and exports need no account, key, or network.
- **Browser processing** runs locally in a Web Worker. Opening the hosted page contacts the host, but this conversion step does not upload the selected file.
- Check the provider, model and selected content before confirming a cloud request. A prompt may include text from the attachments you chose.
- **Keys stay in the OS:** API keys go to the operating-system credential store where supported, or live only in the current session. They are never written to settings JSON.
- **Cloud providers** set their own retention policies. Review the selected text before sending it because sensitive-content checks can miss details.
- **Local models** run inference on your machine; model weights are downloaded separately, verified by pinned SHA-256, and remain under their Apache-2.0 terms.
- **Data lives locally:** desktop workspace data persists in app storage (verified across reinstall), Web data in this browser's storage. No telemetry, no CleanText Studio account.

Read [privacy](docs/PRIVACY.md), [AI data handling](docs/AI_PRIVACY.md), and [API configuration](docs/API_CONFIGURATION.md).

<!-- topic:architecture -->

## Architecture

The diagram and test results describe [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0).

React and TypeScript power both clients. The Tauri 2 desktop app talks to a Python engine over JSON Lines. Browser workers run the same Rust table parser as WebAssembly. The CLI and MCP server use the native library. [Rust · WASM](docs/architecture/structure-core.md)

```mermaid
flowchart LR
    UI[React workspace UI<br/>TypeScript + Vite] --> SHELL{Runtime shell}
    SHELL -->|desktop| TAURI[Tauri 2 Rust host]
    TAURI -->|JSON Lines| SIDECAR[Python 3.12 sidecar<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|web| WORKERS[Web Workers<br/>browser cleaning and conversion]
    SIDECAR --> MODELS[Local models via llama.cpp<br/>GGUF with pinned SHA-256]
    SIDECAR --> CLOUD[BYOK providers<br/>OpenAI · DeepSeek · Anthropic · Gemini · compatible]
    CLI["cts / cts-mcp"] --> PY["Python"]
    PY --> NATIVE["cts-structure · Rust"]
    SIDECAR --> NATIVE
    WORKERS --> WASM["cts-structure · WebAssembly"]
```

```text
web/src/                 React UI, TypeScript workers, localization
web/src-tauri/           Rust/Tauri 2 desktop host
web/src-tauri/python/    JSON Lines bridge to the Python sidecar
src/cleantext_studio/    Python engine: cleaners, document, math, intelligence, llm
engine/                  Rust · cts-structure · WASM
evaluation/              deterministic Prompt Studio cases
```

The legacy PySide6 desktop (`python -m cleantext_studio.main`) is the historical v2.x application, kept for core regression coverage. It is not the shipped v3.5.0 desktop entry point.

<!-- topic:quality -->

## Quality & engineering

[v3.5.0 · CI](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50100053589) · [Web](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50103973285) · [Windows](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-windows-installer-acceptance.json) · [macOS](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-macos-dmg-acceptance.json) · [Linux](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-linux-deb-acceptance.json)

- Python 3.12 · pytest · Vitest (77) · Playwright (Chromium, Firefox, WebKit, Mobile WebKit)
- Deterministic Prompt Studio evaluation: 152 of 152 cases (`evaluation/intelligence_cases.json`). This measures rule-based behavior, not real-model output quality.
- Twelve translation catalogs with 929 keys, UI-language consistency, user-visible-string audits, frozen cleaning-behavior checks, and dependency security review run in CI.
- The release includes installer test reports for Windows, macOS and Linux, one build manifest per platform, SHA-256 checksums and a Web software bill of materials.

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

On desktop, download Qwen3.5-2B or Qwen3.5-4B (GGUF) and the llama.cpp runtime separately. You can run them on the CPU. Settings recommends a model for your hardware.

**Are my files uploaded?**

No. Cleanup and conversion run locally on both clients. Only a confirmed AI request sends the selected text to your configured provider.

**Can it convert Word files and equations?**

Both clients export supported equations as editable Word objects. The browser supports a subset of OMML and falls back to text with a warning for unsupported expressions. Check complex Word documents in the desktop app.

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
4. For corrections to a guide or example, follow the [contribution guide](CONTRIBUTING.md).

Do not attach private documents, API keys, personal information, or unredacted logs to public issues. Report security vulnerabilities privately through [SECURITY.md](SECURITY.md). A [GitHub star](https://github.com/SiriZhao/CleanText-Studio) helps others discover the project.

<!-- topic:developer -->

## For developers

> Use the [v3.5.0 source](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0) for the commands below. This branch hosts downloads, guides and examples. New development takes place in a separate repository. Existing MIT rights remain unchanged. [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)

The shipped desktop app is Tauri 2 (Rust) hosting the React/TypeScript workspace with a Python 3.12 sidecar over JSON Lines. Node.js 24.14.0 and Rust stable are pinned by CI.

Web development, from `web/`:

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # Vite dev server, web mode
npm run typecheck && npm test && npm run build
npx playwright install chromium firefox webkit
npm run e2e        # Playwright, Chromium/Firefox/WebKit
```

Desktop development, from the repository root first, then `web/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,mcp]" -c requirements.lock -c requirements-mcp.lock
cd web
rustup target add wasm32-unknown-unknown
npm ci
python src-tauri/build_sidecar.py   # native build for your OS
npm run tauri:dev                    # run the desktop app
npm run tauri:build                  # package installers
```

Windows desktop builds use WebView2 and MSVC; the installer needs Inno Setup. Core checks are `ruff check .`, `mypy src`, and `python -m pytest`; CI adds localization, frozen-cleanup, conversion-regression, dependency-security, and platform packaging gates. The legacy PySide6 app (`python -m cleantext_studio.main`) remains available for core regression work, not as the v3.5.0 product entry.

<!-- topic:limitations -->

## Known limits

- Structure-aware conversion does not guarantee lossless or pixel-identical round-tripping; review diagnostics and open important exports in the target application.
- Desktop `.doc` conversion requires a local LibreOffice installation.
- Only supported formulas parse into editable Word equations; malformed or unsupported expressions need review.
- Cloud requests depend on your provider's availability, terms, and charges.
- Windows packages are unsigned; the macOS package is ad-hoc signed and not notarized.
- The deterministic Prompt Studio evaluation measures rule-based behavior, not real-model output quality.

<!-- topic:license -->

## Project information

CleanText Studio is distributed under the [MIT License](LICENSE). See the [changelog](CHANGELOG.md) for project history, [security policy](SECURITY.md) for vulnerability reports, [third-party licenses](THIRD_PARTY_LICENSES.md) and [notices](THIRD_PARTY_NOTICES.md) for dependency attribution, and [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases) for published builds. Model weights are Apache-2.0 licensed and downloaded separately. Maintainer: SiriZhao. Focused bug reports, documentation improvements, and localization contributions are welcome.
