<p align="center">
  <img src="assets/icon.png" width="96" alt="CleanText Studio logo">
</p>

<h1 align="center">CleanText Studio</h1>

> **CleanText Studio v2.5.5 stable release** · [Use the Web workspace](https://sirizhao.github.io/CleanText-Studio/) · [Download desktop builds](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Run locally](web/README.md)
>
> CleanText Studio is an open-source Document & Markdown Studio for humans and AI agents. Text Cleaning removes presentation residue. Document Conversion preserves structure across Markdown, TXT, DOCX, and real binary DOC input through the desktop LibreOffice bridge.


<p align="center"><strong>An open-source Document & Markdown Studio for humans and AI agents.</strong></p>

<p align="center">
  A privacy-first, local-first AI text cleanup and document formatting application for Windows, macOS, and Linux.
</p>

<p align="center">
  <a href="README.md"><strong>English</strong></a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.zh-TW.md">繁體中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.ar.md">العربية</a> ·
  <a href="README.hi.md">हिन्दी</a>
</p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases"><img src="https://img.shields.io/github/v/tag/SiriZhao/CleanText-Studio?label=release&sort=semver" alt="Latest tag"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB" alt="Python 3.12">
  <img src="https://img.shields.io/badge/Windows-x64-0078D4" alt="Windows x64">
  <img src="https://img.shields.io/badge/macOS-Apple%20Silicon-000000" alt="macOS Apple Silicon">
  <img src="https://img.shields.io/badge/Linux-x86_64-FCC624" alt="Linux x86_64">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2ea44f" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/open%20source-community%20welcome-8250df" alt="Open source">
</p>

<p align="center">
  <a href="#download"><strong>Download for Windows, macOS, and Linux</strong></a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#contributing">Contribute</a>
</p>

<div align="center">
  <img src="assets/screenshots/v2.5.5/locale-main-en.png" alt="CleanText Studio showing source text, cleanup controls, and a structured result" width="100%">
</div>

On desktop, switch between cleanup and file conversion from the sidebar without losing your current documents. Under **Settings**, change **Interface language** and **Theme**. Both follow the system by default and remember your choices. The Web workspace supports the same 12 interface languages and downloads cleanup results as UTF-8 TXT, Word DOCX, or structured Markdown. Files stay in the browser. Web DOCX conversion may simplify Word-specific objects and preserves formulas as text.

>  [v2.5.5 ? Original build](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5).**Released:** v2.5.5 · **Desktop downloads:** [GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · **Web workspace:** [open online](https://sirizhao.github.io/CleanText-Studio/)

CleanText Studio helps turn copied pages, notes, and AI-assisted drafts into editable documents without flattening their useful structure. It cleans presentation residue, recovers headings, lists, tables, and supported mathematical expressions, then exports polished DOCX or UTF-8 TXT files.

The v2.5.0 Document Conversion workspace keeps Markdown as a first-class format. It converts TXT, Markdown, and DOCX through the shared `DocumentTree`, offers an Agent-ready Markdown preset, and reports compatibility fallbacks. The static Web workspace processes Markdown, TXT, and DOCX locally in your browser. [Use the online workspace](https://sirizhao.github.io/CleanText-Studio/) or see [local Web setup](web/README.md). Real binary `.doc` conversion is desktop-only and uses a locally installed LibreOffice bridge.

- **Keep structure:** recover headings, quotations, lists, tables, links, and paragraphs instead of treating the document as a character stream.
- **Keep formulas editable:** detect supported LaTeX, import supported Word OMML, and emit native Word OMML equations.
- **Keep DOCX structure native:** open Word documents through a canonical tree, preserve merged table cells, and clean without flattening the source back to text.
- **Keep control local:** basic cleanup, preview, and export work on-device; optional AI refinement is explicitly user initiated.
- **Keep review in the loop:** inspect Text mode or Preview mode before exporting.

## ✨ Features

### AI text cleanup for document quality

CleanText Studio is a writing-productivity and document-formatting tool. It removes unnecessary formatting residue from copied and AI-assisted text while preserving meaning. Its purpose is document quality, structure recovery, and export.

- Remove Markdown markers, emphasis residue, horizontal rules, copied HTML fragments, decorative emoji, and fragmented instruction labels.
- Restore natural paragraphs with compact, smart-section, or preserve-all line-break modes.
- Choose how display text, links, and standalone URLs should be kept.

### Markdown cleanup

Remove presentation-only Markdown while retaining the content that a document needs: headings, emphasis meaning, links, code, and tables can be handled independently instead of by a destructive global replacement.

### Paragraph refinement

Choose whether short source wraps should become compact prose, remain separated at meaningful boundaries, or retain every paragraph break for editorial review.

## Document Structure Recovery Engine

v2.1.0 turns the protected output of cleaning into one typed `DocumentTree`.
Text mode, document preview, structure reporting, and DOCX export consume that
same tree, so tables and formulas are not independently re-detected by each
output path.

- Headings and hierarchy
- Ordered and unordered lists
- Quotes and code blocks
- Markdown tables and cleaned cells
- Paragraphs, links, and source-aware inline runs
- Stable node IDs, source ranges, validation warnings, and explicit fallback metadata

For native DOCX input, the source adapter reads paragraphs, lists, hyperlinks,
tables, merged cells, formulas, and body order directly into the canonical
tree. Unedited DOCX text stays structure-aware during cleaning; editing the
text projection invalidates the source tree and switches back to the normal
text recovery path. Word OMML is imported into the same formula AST used by
Preview and DOCX export, so supported equations can round-trip through
`Formula AST -> OMML -> Formula AST` without being treated as plain text.

Merged tables are represented with row spans, column spans, merge anchors, and
continuation cells in both the canonical AST and Preview. DOCX `w:gridSpan` and
`w:vMerge`, plus HTML `rowspan` and `colspan`, map to that shared model and are
restored during Word export.

The complex regression fixture contains 33 headings, 20 Markdown tables, 160
data rows, 1,221 table cells including headers, and 39 formula nodes. The
v2.1.0 parity gate verifies the same 20 tables, 180 table rows, 1,221 cells and
39 editable OMML equations in the generated DOCX, with zero supported LaTeX
residue. Unsupported or malformed custom expressions remain reviewable and are
reported; CleanText Studio does not claim complete LaTeX coverage.

### Headings and lists

Use preservation or naturalization modes to keep useful hierarchy without carrying accidental Markdown markers into a professional document.

### Tables and quotations

Markdown table cells receive the same cleanup protection as normal prose, and quotations/code blocks remain distinct blocks rather than being merged into surrounding text.

v2.1.0 adds canonical merged-cell support. Preview uses real row/column spans,
and DOCX export writes horizontal and vertical merges from the same tree.
HTML merged tables are accepted as input and converted to the same canonical
representation.

### Advanced formula support

Formula handling is deliberately structural rather than a collection of display-text replacements.

- Detect `$...$`, `$$...$$`, `\(...\)`, `\[...]`, and bounded bare formula candidates in prose, lists, and table cells.
- Parse a safe LaTeX subset into one AST shared by Preview and DOCX export.
- Support fractions, indexed roots, scripts, delimiters, accents, common styles, Greek symbols, functions, integrals, sums, products, limits, and supported matrices.
- Export supported formulas as editable Word OMML instead of visible LaTeX source.
- Import supported Word OMML into the formula AST instead of losing native equations to text flattening.

**Detection boundaries.**

Formula candidates are protected before ordinary cleanup. The detector rejects obvious URLs, Windows paths, code-like text, and currency-like dollar values to avoid turning normal text into equations.

**Formula normalization.**

Spacing and obvious delimiter problems can be normalized within the protected formula run. The source text around an inline formula stays ordinary text and keeps its punctuation.

**Word OMML.**

Supported formulas become native Office Math elements such as fractions, roots, scripts, accents, delimiters, matrices, and n-ary operators. They are intended to remain editable in Word.

**OMML import.**

When a DOCX already contains native Office Math, the adapter preserves formula
boundaries and parses supported structures into the shared AST. Unsupported
OMML is kept visible in the text projection, marked with a warning, and never
silently replaced by a partial equation.

### Export and review

| Capability | What you get |
| --- | --- |
| **DOCX export** | Native Word headings, lists, tables, and supported editable equations. |
| **TXT export** | A clean UTF-8 text handoff without rich document objects. |
| **Markdown input** | Clean Markdown/MD source while preserving meaningful structure. |
| **Text and Preview modes** | Review normalized text or a document-oriented preview before exporting. |

### DOCX export

Use DOCX when a recipient needs an editable document with headings, lists, native tables, and supported equations. The exporter reports structural limitations rather than silently flattening a recognized object.

### TXT export

Use TXT for a portable UTF-8 handoff. It retains normalized text semantics but intentionally cannot encode native Word tables or OMML objects.

**Preview before delivery.**

Preview mode renders the same block and formula model used by export. It is a review surface, not a separate rewrite engine.

### Privacy first

- Basic cleanup, preview, and DOCX/TXT export are performed locally.
- Text is not uploaded merely because it is pasted, cleaned, previewed, or exported.
- AI enhancement is optional and uses a provider, endpoint, model, and API key chosen by you.
- API keys are never included in exported document configuration.

**Local processing.**

Local cleanup does not require an account. The application has no shared public key and does not upload a document as part of ordinary paste, preview, cleaning, or export.

**User-owned AI access.**

When AI refinement is used, the selected provider receives only the material required by that user-initiated request. Provider terms and your organization’s sharing policy still apply.

## Screenshots

<div align="center">
  <img src="assets/screenshots/v2.5.5/web-light.png" alt="Browser workspace in Light appearance" width="48%">
  <img src="assets/screenshots/v2.5.5/desktop-dark.png" alt="Desktop workspace in Dark appearance" width="48%">
  <img src="assets/screenshots/v2.5.5/web-collapsed.png" alt="Browser workspace with collapsed navigation" width="48%">
</div>

<div align="center">
  <img src="assets/screenshots/v2.5.5/desktop-collapsed.png" alt="Desktop preview and collapsed navigation with the rules inspector open" width="48%">
  <img src="assets/screenshots/v2.5.5/web-dark.png" alt="Browser workspace in Dark appearance" width="48%">
  <img src="assets/screenshots/v2.5.5/desktop-conversion.png" alt="Desktop Markdown to DOCX conversion" width="48%">
<img src="assets/screenshots/v2.5.5/desktop-settings-language.png" alt="desktop settings language" width="45%">
<img src="assets/screenshots/v2.5.5/desktop-settings-theme.png" alt="desktop settings theme" width="45%">
<img src="assets/screenshots/v2.5.5/web-export.png" alt="web export" width="45%">
</div>

<div align="center">
  <img src="assets/screenshots/v2.5.5/desktop-about.png" alt="Desktop About and help" width="48%">
  <img src="assets/screenshots/v2.5.5/web-mobile.png" alt="Mobile browser workspace" width="48%">
  <img src="assets/screenshots/v2.5.5/web-about.png" alt="Browser About and help" width="48%">
</div>

All screenshots are captured from the real Qt application with public sample content. They contain no API key, private path, browser window, or generated mockup.

<a id="download"></a>

## Download for Windows, macOS, and Linux

CleanText Studio v2.5.5 ships Windows x64, macOS arm64, and Linux x86_64 packages. Use the [v2.5.5 GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) for downloads, release notes, and SHA256 checksums.

**[Latest release](https://github.com/SiriZhao/CleanText-Studio/releases/latest)**

| Package | Best for | Notes |
| --- | --- | --- |
| **Windows Installer** | Everyday use | Per-user install, Start-menu entry, and uninstall support. |
| **Portable ZIP** | A self-contained folder | Extract first, then run the executable; no separate Python install. |
| **macOS ZIP** | Apple Silicon | Extract and open `CleanText Studio.app`; unsigned build. |
| **Linux tar.gz** | Standalone folder | Extract and run `CleanText-Studio.sh`. |
| **SHA256SUMS.txt** | Download verification | Compare your downloaded package before installation. |

> v2.5.5 is the official stable release. Download the package for your platform and verify it with the included SHA256SUMS.txt.

### Installer

Choose the installer when you want normal Windows integration, a Start-menu entry, and uninstallation through Windows.

### Portable version

Choose the portable ZIP when you want a self-contained folder. Extract it to a writable location and keep the extracted files together.

### macOS (Apple Silicon)

Download `CleanText-Studio-v2.5.5-macOS-arm64.zip`, extract it, and open
`CleanText Studio.app`. This is an unsigned build. macOS may show a
Gatekeeper warning on first launch; do not disable system security.

### Linux (x86_64)

Download `CleanText-Studio-v2.5.5-Linux-x86_64.tar.gz` and extract it:

```bash
tar -xzf CleanText-Studio-v2.5.5-Linux-x86_64.tar.gz
./CleanText-Studio-v2.5.5-Linux-x86_64/CleanText-Studio.sh
```


Published release filenames:

- `CleanText-Studio-v2.5.5-Windows-x64-Setup.exe`
- `CleanText-Studio-v2.5.5-Windows-x64-Portable.zip`
- `CleanText-Studio-v2.5.5-macOS-arm64.zip`
- `CleanText-Studio-v2.5.5-Linux-x86_64.tar.gz`
- `CleanText-Studio-v2.5.5-Web.zip`
- `CleanText-Studio-v2.5.5-Windows-x64-SBOM.cdx.json`
- `CleanText-Studio-v2.5.5-macOS-arm64-SBOM.cdx.json`
- `CleanText-Studio-v2.5.5-Linux-x86_64-SBOM.cdx.json`
- `CleanText-Studio-v2.5.5-Web-SBOM.cdx.json`
- `SHA256SUMS.txt`

### Verify a download

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-Windows-x64-Setup.exe -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

## Quick start

1. **Paste or open text.** Add copied text, Markdown, TXT, or a supported document.
2. **Choose cleanup rules.** Select a preset, then adjust Markdown, links, paragraphs, headings/lists, tables, and formula options.
3. **Process and review.** Click **Clean**, switch between Text and Preview modes, and inspect the result.
4. **Export.** Choose Word for recovered document structure or TXT for a portable normalized text file.

### Import text

Paste directly into the source panel or open supported text/document input. Keep the original source when working with archival, contractual, or publication material.

### Select rules

Start with a preset, then change only the settings needed for the current document. Cleaning selections are stable values rather than translated labels.

### Review output

Use Text mode to inspect normalized text and Preview mode to inspect headings, lists, tables, and formulas before committing to an export.

## A short before-and-after example

**Input**

```markdown
### **Research notes** ✨
---

Read the **draft** first.

- Keep the main conclusion
- Remove decorative labels

| Item | Value |
| --- | --- |
| Formula | \( E = mc^2 \) |

https://example.com/reference
```

**Result**

```text
Research notes

Read the draft first.

• Keep the main conclusion
• Remove decorative labels

The table and supported formula remain structured in Preview and DOCX export.
```

## Tables, formulas, and Word export

Markdown tables become structured table blocks. Preview mode displays a table, and DOCX export writes a native Word table with a header row and content-aware widths.

For formulas, CleanText Studio protects supported math while surrounding prose is cleaned. v2.1.0 specifically improves expressions embedded in prose, lists, and table cells. The opinion-dynamics regression maps 172 source math nodes to 172 Preview and DOCX nodes with no dropped, duplicated, moved, failure-marker, or supported raw-LaTeX nodes.

<div align="center">
  <img src="assets/screenshots/v2.5.5/web-conversion.png" alt="Browser conversion result" width="72%">
</div>

### Table workflow

Review table headers, cells, and layout in Preview mode. The DOCX result is a native table rather than a pasted Markdown separator grid.

### Formula workflow

Keep formulas in their textual context. For supported syntax, export Word equations as OMML; for unknown macros, review the whole-formula fallback warning before delivery.

## Optional AI refinement (BYOK)

AI refinement is optional. Local cleanup does not require an account, a network connection, or an API key. When you deliberately use AI refinement, you supply your own provider configuration and API key. DeepSeek and other providers exposed by the installed configuration are presented in the AI settings dialog; review the selected provider’s data terms before sending sensitive material.

### Provider configuration

Provider, endpoint, model, API style, and key storage are configured in the application. Technical IDs remain independent from localized display labels.

### Data flow

The app does not operate a shared proxy API. A request travels only to the provider endpoint you configure when you explicitly request AI refinement.

## Localization and themes

The desktop UI supports Simplified Chinese, Traditional Chinese, English, Japanese, Korean, Spanish, French, German, Brazilian Portuguese, Russian, Arabic, and Hindi. Language changes occur at runtime and retain the source, result, selections, and undo state. Arabic uses RTL layout while URLs, code, and technical values remain readable.

Light and dark themes share a rounded component system. The project does not redistribute Apple PingFang fonts.

### Languages

Twelve official UI catalogs are checked for key completeness and runtime text consistency. Community review of translations is welcome.

### Themes

The light and dark palettes use the same card, focus, checkbox, and scroll-surface rules so visual hierarchy remains consistent.

## System requirements

- Windows / macOS / Linux
- A current supported Windows, macOS, or Linux desktop environment
- No separate Python runtime for release packages
- Internet only for GitHub downloads, external links, or an AI request you explicitly make

Windows SmartScreen can warn about a new unsigned or low-reputation build. Download from the repository Releases page, verify the SHA256 checksum, and follow your organization’s installation policy.

### Offline use

No network connection is needed for local cleanup, preview, or DOCX/TXT export after installation.

## Run from source

### Windows

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\pip install -e ".[dev]"
$env:PYTHONPATH = "src"
.\.venv\Scripts\python -m cleantext_studio.main
```

### macOS and Linux

```bash
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
python3.12 -m venv .venv
.venv/bin/pip install -e ".[dev]"
PYTHONPATH=src .venv/bin/python -m cleantext_studio.main
```

### Development environment

Use Python 3.12 and the development extras. All platform tooling is exercised by CI on real Windows, macOS, and Linux runners.

## Test and build

### Windows build

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\ruff check .
.\.venv\Scripts\mypy src/cleantext_studio
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python scripts/check_translations.py
.\.venv\Scripts\python scripts/audit_user_visible_strings.py
.\.venv\Scripts\pip-audit -r requirements.lock
.\.venv\Scripts\python scripts/verify_cleaning_freeze.py
.\scripts\build_windows.ps1
```

### macOS and Linux build

```bash
PYTHONPATH=src .venv/bin/ruff check .
PYTHONPATH=src .venv/bin/mypy src
QT_QPA_PLATFORM=offscreen PYTHONPATH=src .venv/bin/pytest -q
.venv/bin/python scripts/check_translations.py
.venv/bin/python scripts/audit_user_visible_strings.py
.venv/bin/pip-audit -r requirements.lock
.venv/bin/python scripts/verify_cleaning_freeze.py
python -m PyInstaller --noconfirm --clean cleantext-studio.spec
python scripts/package_posix.py
```

The build writes platform packages, checksums, an SBOM, and
release notes to `dist/`. Build output is intentionally not committed.

### Quality gates

Ruff, mypy, pytest, package coverage gates, translation checks,
user-visible string audits, dependency audits, screenshot checks, and the
cleaning freeze guard run locally and in CI. A change that affects stable
cleanup output must explain and test that compatibility impact.

## Project architecture

```text
src/cleantext_studio/
├── cleaners/    stable cleanup pipeline and document blocks
├── math/        detection, parsing, preview, and Word OMML rendering
├── exporters/   DOCX and TXT export
├── i18n/        runtime locale service and catalogs
├── ui/          themes, cards, and desktop widgets
└── llm/         optional user-configured AI providers
```

### Presentation layer

The desktop UI, theme system, and i18n service render stable data and message IDs. Switching language or theme should not re-run cleanup or change the document state.

### Core layer

Cleaners, formula parsing, table handling, and exporters consume structured document blocks. This separation keeps UI work from silently changing content semantics.

## Roadmap

### v1.5 — completed

- Runtime multilingual UI
- Formula detection and Word OMML export
- Native Word tables, DOCX export, and Windows packaging

### Future exploration

- Linux support
- macOS support
- Plugin system
- More optional AI providers

Roadmap items are not promises or currently released platforms.

### Community priorities

High-quality bug reports, translation review, documentation improvements, and reproducible export fixtures are particularly useful contributions.

## Known limitations

- Unknown custom LaTeX macros can require a readable whole-formula fallback instead of native Word equations.
- DOCX import preserves supported structure, merged cells, and OMML, but it cannot preserve every original Word layout, embedded object, page setting, or style.
- Unsupported Word OMML remains visible and reviewable, but it is not silently converted to a guessed formula.
- TXT cannot carry native Word tables or editable equations.
- Markdown, TXT, and DOCX are supported conversion formats. Legacy binary DOC input is desktop-only and requires a local LibreOffice bridge; the browser handles Markdown, TXT, and DOCX files up to 20 MiB.
- The Windows x64 package is unsigned. The macOS arm64 ZIP is unsigned and not notarized; the operating system may require approval at first launch.

## FAQ

**Do I need to be online?** No. Local cleanup, preview, and local export work offline. Networking is needed only for actions you choose, such as AI refinement or opening external links.

### Is my text uploaded automatically?

**Will my document be uploaded?** Not for normal local processing. A third-party request occurs only when you explicitly invoke AI refinement with your own provider.

### Is an API key required?

**Do I need an API key?** No. A key is only needed for optional AI refinement.

### Which documents are supported?

**Why is Word export recommended?** DOCX preserves recovered hierarchy, native tables, and supported editable equations more faithfully than TXT.

### Are equations editable?

**Are formulas editable?** Supported formulas are exported as Word OMML equations. Check unknown custom macros before publishing a document.

### How do I switch language or theme?

Use the language and theme controls in the desktop UI. Runtime switching retains the current document and cleanup choices.

### How can I contribute?

**How can I report an issue?** Use the issue templates and include a minimal, non-sensitive sample plus the expected result.

## Contributing

Contributions are welcome: bug reports, focused fixes, tests, documentation, translations, and platform research. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request and [SECURITY.md](SECURITY.md) before reporting a vulnerability.

If CleanText Studio saves you time, a **Star** helps other developers discover it and supports continued maintenance. ⭐

## Showcase and launch material

- [Why CleanText Studio?](docs/showcase.md)
- [GitHub launch copy](docs/launch/github-launch.md)
- [Open-source launch kit](docs/launch/README.md)
- [Translation glossary](docs/TRANSLATION_GLOSSARY.md)

## License

CleanText Studio is available under the [MIT License](LICENSE). See [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) for dependency and font notices.
