# CleanText Studio v3.5.0 product facts

The release metadata lives in `release.yml`. The v3.5.0 workspace uses the
shared Rust and WebAssembly table scanner. Platform wheels provide the CLI
and optional MCP server. AI Writing supports manual revisions and selective
application of edits. Prompt Studio starts with a task and a template picker.
The asset library and inspector open on demand.

## Positioning

- Describe the main tasks in the opening line. Readers can clean copied
  text, convert Markdown to editable Word documents and review AI edits.
  The repository About text also covers prompts, the CLI and local MCP.
- Desktop (Tauri 2) and Web (static React/Vite) share one React workspace UI.
- MIT licensed, no CleanText Studio account, no telemetry.

## Shipped workspaces (verified in `web/src/App.tsx` navigation)

1. **Text Cleaning** (`clean`) - deterministic cleaning rules for Markdown
   marks, emoji, fragmented action labels, URLs, paragraph breaks, and formula
   protection; source/result panels with structured preview; copy or export to
   TXT, Markdown, DOCX; `Ctrl + Enter` runs processing. No AI, key, or network
   needed. (`src/cleantext_studio/cleaners`)
2. **Document Conversion** (`convert`) - Markdown, TXT, and DOCX in every
   direction; legacy binary `.doc` on desktop through a local LibreOffice
   bridge; both clients queue up to 100 files (20 MiB per file); structured
   document tree preserves native Word tables, supported merged cells, and
   recognized OMML/LaTeX-like equations as editable Word equations; presets
   including Agent-ready Markdown; diagnostics for content that needs review.
   (`src/cleantext_studio/document`, `docs/DOCUMENT_CONVERSION.md`)
3. **AI Writing** (`ai`, `WritingWorkspace.tsx` + `writing-tools.ts`) - tools:
   proofread, polish, rewrite in a style, shorten, expand, translate, language
   fixes, and custom instructions; per-tool parameters (intensity, audience,
   goal, length, structure) and content protections (headings, lists,
   Markdown, tables, names); process selected text only; result arrives in a
   separate editor with Diff review, accept/reject, and apply-to-source;
   drafts persist across workspace switches; resizable panes use the shared
   lightweight `ResizableSeparator`. Editing, organizing, and exporting work
   in Web and desktop; model setup and inference are desktop-only.
4. **Prompt Studio** (`prompts`, `PromptStudio.tsx` + `studio-domain.ts` +
   `PromptTools.tsx`) - 90 built-in templates across 9 categories (academic,
   assistant, coding, configuration, custom, image, multi-step, research,
   token optimization); structured sections (Objective, Workflow,
   Requirements, Acceptance Criteria); 13 variable types; attachments with
   selected ranges and summaries; project context; delegate profiles,
   policies, and workflow nodes; token budget with estimation; revision
   history with restore and field diff; static review findings with
   apply-fix; assertion rules (`contains:`, `json`, `maxLength:`), test
   input, second-model comparison, and temperature for model runs; export of
   the assembled prompt and workspace files. Deterministic assembly works in
   Web and desktop; model-assisted runs need desktop inference. Templates
   prepare prompts for developer and agent workflows; the app does not call,
   control, or officially integrate with Codex, Claude Code, or other agents.
5. **Settings & About** (`settings`, `SettingsWorkspace.tsx` +
   `ModelSettings.tsx`) - Appearance (system/light/dark theme, 12 interface
   languages including Arabic RTL); AI & Models (local model catalog,
   downloads, storage directory, default model); Providers (BYOK cloud
   configuration); Privacy (AI network settings and data handling);
   Storage (backup export/import, cache clear); Updates (automatic check,
   stable/beta channel, manual check). Model pages and provider management
   are desktop; Web keeps appearance, storage notes, and about.

## Models and inference (desktop)

- Local models: Qwen3.5-2B (Lite tier, Q4_K_M GGUF, about 1.4 GB) and
  Qwen3.5-4B (Standard tier, Q4_K_M GGUF, about 3.0 GB), Apache-2.0, pinned
  Hugging Face revisions with SHA-256 verification, run through the separately
  downloaded llama.cpp runtime (`b12864`); hardware detection recommends a tier;
  downloads show progress and can be cancelled.
  (`src/cleantext_studio/intelligence/model_catalog.py`)
- Cloud providers (BYOK): OpenAI, DeepSeek, Anthropic, Gemini, and any
  OpenAI-compatible endpoint; default base URLs per provider; HTTPS required
  except localhost; API keys go to the operating-system credential store
  where supported, or stay in the current session; keys are never written to
  settings JSON. (`src/cleantext_studio/llm`)
- Every cloud request is explicit: the UI shows the selected text, provider,
  model, and request size, and the user confirms before sending.
- AI networking controls model downloads, runtime downloads and cloud
  requests. Update checks have a separate setting.

## Update mechanism

- Desktop checks GitHub Releases for newer versions, supports stable and beta
  channels, recommends the matching platform asset, and exposes the release
  checksum asset; users verify downloads with `SHA256SUMS.txt`.
  (`web/src/updates.ts`, `.github/workflows/release.yml`)

## Desktop vs Web boundaries

- Both: text cleaning, Markdown/TXT/DOCX conversion, structured preview,
  diagnostics, 12 languages, 3 themes, AI Writing editing workflows, Prompt
  Studio authoring and deterministic assembly, local persistence, a
  conversion queue of up to 100 files and editable Word equation export
  for supported expressions. See `web/src/App.tsx` and the Web round-trip
  test in `web/e2e/document-pipeline.spec.ts`.
- Desktop only: Python sidecar engine, legacy `.doc` (local
  LibreOffice), native Word table/equation fidelity, local model management
  and inference, cloud provider inference, native file dialogs and clipboard
  integration, update checks, IndexedDB-backed workspace persistence across
  reinstall (verified in the Windows acceptance evidence).
- Web limits: 20 MiB per file. The browser supports a subset of OMML and
  falls back to text with warnings for unsupported expressions. DOCX import
  may simplify Word objects. The hosted page needs a network connection.

## Architecture (v3.5.0 shipped)

- `web/src`: React + TypeScript + Vite; Web Workers run browser cleaning
  and conversion; `web/src/product` holds the shared workspaces.
- `engine/`: Rust table recognition, compiled to WebAssembly for the browser
  and a native library for the Python engine, CLI and MCP server.
- `web/src-tauri`: Rust host on Tauri 2; WebView2 (Windows), WKWebView
  (macOS), WebKitGTK (Linux); JSON Lines bridge in `web/src-tauri/python`.
- `src/cleantext_studio`: Python 3.12 engine - `cleaners`, `document`,
  `math`, `converters`, `intelligence` (models, downloads, hardware, prompt
  studio services), `llm` (providers, credentials).
- The legacy PySide6 desktop (`python -m cleantext_studio.main`) is the
  historical v2.x application kept for core regression coverage. It is not
  the shipped v3.5.0 desktop entry; READMEs must not present it as the
  product or as the primary development entry.
- The README diagram reflects: React UI -> Tauri Rust host -> JSON Lines ->
  Python sidecar; and browser workers for the Web client.

## Development entry points (verified `web/package.json` scripts)

- Web: `npm ci`, `npm run dev` (Vite web mode), `npm run typecheck`,
  `npm test` (Vitest), `npm run build`, `npm run e2e` (Playwright).
- Desktop: install the locked dev and MCP dependencies per
  [development instructions](../DEVELOPMENT.md), then from `web/`:
  `python src-tauri/build_sidecar.py` (native per-OS build),
  `npm run tauri:dev`, `npm run tauri:build`. Node.js 24.14.0 and Rust
  stable are pinned by CI; Windows needs WebView2 and MSVC, Inno Setup for
  the installer.
- Checks: `ruff check .`, `mypy src`, `python -m pytest`, plus the web suite.

## Quality and release evidence (v3.5.0)

- Run the Python coverage gates, 77 Vitest cases and the Playwright suite on
  Chromium, Firefox, WebKit and a mobile viewport. The 152 deterministic
  cases in `evaluation/intelligence_cases.json` cover rule-based behavior.
  The UI has 12 translation catalogs with 929 keys each.
- Native acceptance on GitHub Actions: Windows (fresh install, custom and
  spaced paths, protected-path recovery, v2.5.5-r1 upgrade, launch and smoke,
  uninstall, reinstall, IndexedDB persistence), macOS arm64 (DMG install,
  architecture checks, smoke, data retention), Ubuntu 24.04 (DEB install,
  smoke, data retention). Evidence JSONs ship with the release.
- Signing status: Windows packages unsigned; macOS ad-hoc signed, notarization
  not stapled. READMEs must state this honestly.

## Release assets (v3.5.0)

- `CleanText-Studio-v3.5.0-Windows-x64-Setup.exe`
- `CleanText-Studio-v3.5.0-macOS-arm64.dmg`
- `CleanText-Studio-v3.5.0-Linux-x86_64.deb`
- `CleanText-Studio-v3.5.0-Web.zip`
- The three platform wheels install the CLI and the optional MCP extra.
  Desktop installers do not register those commands on PATH.
- `SHA256SUMS.txt` plus per-platform `BUILD_MANIFEST.json` and the Web SBOM.
- Earlier portable ZIP, macOS ZIP, and tar.gz builds exist only in release
  history and must not be described as current distribution.

## Localized README authoring contract

Applies to every README.<locale>.md rewrite. The English README.md is the
canonical information architecture; localizations must carry equivalent
product information, expressed idiomatically.

### Hard rules

1. Keep the version line block byte-compatible with the sync generator: the
   file must contain exactly one <!-- release:begin --> / <!-- release:end -->
   block shaped like the current README.md (stable wording, no candidate
   label). Regenerate with python docs/readme/sync_release.py.
2. Keep all 21 <!-- topic:... --> markers in the README.md order: product,
   toc, whats-new, why, features, showcase, desktop, web, download,
   getting-started, scenarios, conversion, examples, privacy, architecture,
   quality, faq, contribute, developer, limitations, license.
3. Screenshot policy: all locales reuse the same 11 authentic v3.5.0 captures
   under assets/screenshots/current/ (English UI, Web build) and state
   honestly that captures come from the shipped v3.5.0 workspace (Web build;
   the desktop app uses the same interface). Hero is v3-cleanup-light.png
   inside topic:product. Required five references: v3-cleanup-light,
   v3-conversion, v3-ai-writing, v3-prompt-studio, v3-mobile. Write alt text
   in the target language. README.ar.md also features v3-arabic-rtl.png and
   must start with <div dir="rtl"> and close the div at the end.
4. Features section: at least five ### subsections (Text cleanup, File
   conversion, AI Writing, Prompt Studio, Settings & model management). The
   English module names "AI Writing" and "Prompt Studio" must appear at
   least twice each (use the localized UI name plus the English name on
   first mention, e.g. 「AI 写作（AI Writing）」).
5. Desktop vs Web: keep the 17-row capability table (translate the header
   row; keep Yes/No semantics expressed in the target language, and keep the
   boundary wording for partial support).
6. Download & install: link directly to the assets listed in `release.yml`,
   including the three Python wheels and checksums. Keep the four app filenames
   (CleanText-Studio-v3.5.0-Windows-x64-Setup.exe,
   CleanText-Studio-v3.5.0-macOS-arm64.dmg,
   CleanText-Studio-v3.5.0-Linux-x86_64.deb,
   CleanText-Studio-v3.5.0-Web.zip), keep the signing/ad-hoc notice honest,
   do not present portable packages as current distribution.
7. Developer section: web-first commands (npm ci / npm run dev / typecheck /
   test / build / e2e) plus desktop path (python src-tauri/build_sidecar.py
   and npm run tauri:dev). If python -m cleantext_studio.main is mentioned,
   the same line must label it PySide6/legacy v2.x.
8. Tone: stable-release facts only. No candidate wording outside the release
   block, no future tense for shipped features, no marketing superlatives,
   no "coming soon"/roadmap phrasing, no claim that native speakers
   reviewed text.
9. Anchors: table-of-contents links must resolve under GitHub slug rules for
   the localized headings; verify with scripts/check_readme_quality.py.
10. Keep links to docs (USER_GUIDE, DOCUMENT_CONVERSION, AI_PRIVACY,
    API_CONFIGURATION, PRIVACY, RELEASE, TRANSLATION_GUIDE, DEVELOPMENT,
    FAQ if present), governance files (CONTRIBUTING.md, SECURITY.md,
    CHANGELOG.md, THIRD_PARTY_LICENSES.md), and the 12-language bar labels
    exactly as in docs/readme/locales.yml.

### Real UI labels per locale (src/cleantext_studio/i18n/translations)

| locale | text cleanup | file conversion | AI writing | prompt studio | settings | about |
| --- | --- | --- | --- | --- | --- | --- |
| zh-CN | 文本清理 | 格式转换 | AI 写作 | 指令工坊 | 设置 | 关于与帮助 |
| zh-TW | 文字清理 | 格式轉換 | AI 寫作 | 指令工坊 | 設定 | 關於與說明 |
| ja | テキスト整形 | ファイル変換 | AI ライティング | プロンプトスタジオ | 設定 | アプリ情報とヘルプ |
| ko | 텍스트 정리 | 파일 변환 | AI 글쓰기 | 프롬프트 스튜디오 | 설정 | 정보 및 도움말 |
| es | Limpieza de texto | Conversión de archivos | Escritura con IA | Estudio de instrucciones | Ajustes | Acerca de y ayuda |
| fr | Nettoyage du texte | Conversion de fichiers | Rédaction assistée | Atelier de prompts | Paramètres | À propos et aide |
| de | Textbereinigung | Dateikonvertierung | KI-Schreibwerkstatt | Prompt-Studio | Einstellungen | Info und Hilfe |
| pt-BR | Limpeza de texto | Conversão de arquivos | Escrita com IA | Estúdio de prompts | Configurações | Sobre e ajuda |
| ru | Очистка текста | Преобразование файлов | ИИ-редактор | Студия инструкций | Настройки | О программе и справка |
| ar | تنظيف النص | تحويل الملفات | الكتابة بالذكاء الاصطناعي | استوديو التعليمات | إعدادات | حول ومساعدة |
| hi | पाठ सफ़ाई | फ़ाइल रूपांतरण | AI लेखन | प्रॉम्प्ट स्टूडियो | सेटिंग्स | परिचय और सहायता |
| en | Text cleanup | File conversion | AI Writing | Prompt Studio | Settings | About & help |

Action-button labels: zh-CN 开始清洗 / 开始转换; ja クリーニング開始 / 文書を変換;
ko 정리 시작 / 문서 변환; use the catalog values for the other locales.

Preset and toggle labels (conversion.agent / product.writing.selection):
ar: Markdown لوكلاء الذكاء الاصطناعي / نص مختارة من العملية; de_DE: Markdown für KI-Agenten / Ausgewählter Prozesstext; en_US: Agent-ready Markdown / Process selected text; es_ES: Markdown para agentes de IA / Proceso de texto seleccionado; fr_FR: Markdown pour agents IA / Traitement du texte sélectionné; hi_IN: AI एजेंट के लिए Markdown / प्रक्रिया चयनित पाठ; ja_JP: AI エージェント向け Markdown / 選択したテキストの処理; ko_KR: AI 에이전트용 Markdown / 선택된 텍스트; pt_BR: Markdown para agentes de IA / Processar o texto seleccionado; ru_RU: Markdown для ИИ-агентов / Выбранный текст; zh_CN: 面向 AI 代理的 Markdown / 处理选区; zh_TW: 適用於 AI 代理的 Markdown / 處理選區
