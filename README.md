<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>An open-source document and Markdown workspace for people and AI agents.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिंदी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">MIT License</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Open the Web workspace</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Download desktop apps</a> · <a href="docs/USER_GUIDE.md">User guide</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [Latest release](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![CleanText Studio desktop workspace](assets/screenshots/current/locale-main-en.png)
![Desktop conversion workspace](assets/screenshots/current/desktop-conversion.png)
![Web conversion workspace](assets/screenshots/current/web-conversion.png)
![Dark Web workspace](assets/screenshots/current/web-dark.png)
![Mobile Web workspace](assets/screenshots/current/web-mobile.png)
![Collapsed desktop navigation](assets/screenshots/current/desktop-collapsed.png)
![Collapsed Web navigation](assets/screenshots/current/web-collapsed.png)
![Desktop dark theme](assets/screenshots/current/desktop-dark.png)
![Desktop language settings](assets/screenshots/current/desktop-settings-language.png)
![Desktop theme settings](assets/screenshots/current/desktop-settings-theme.png)
![Desktop About dialog](assets/screenshots/current/desktop-about.png)
![Web About dialog](assets/screenshots/current/web-about.png)
![Web export controls](assets/screenshots/current/web-export.png)
![Light Web workspace](assets/screenshots/current/web-light.png)

CleanText Studio helps turn copied text and working documents into clear, structured Markdown, TXT, and Word files. Use the desktop app for full document cleanup and conversion, or open the browser workspace for local file handling and export.

<!-- topic:why -->
## Why CleanText Studio

- Clean copied or AI-assisted drafts while keeping useful headings, lists, tables, code, links, and supported formulas.
- Convert Markdown, TXT, and DOCX between formats, inspect diagnostics, and choose an Agent-ready Markdown preset that preserves instructions and code.
- Review the result before exporting. Desktop conversion also reads legacy binary DOC files through a locally installed LibreOffice.

<!-- topic:features -->
## What it does

- **Text cleanup:** configurable Markdown, paragraph, URL, and fragmented-label handling.
- **Document structure:** a shared document tree carries headings, lists, tables, merged cells, links, and supported Word equations through preview and export.
- **Conversion:** Markdown, TXT, and DOCX input and output; supported formulas can become editable Word equations. Unsupported features are reported and may need review.
- **Optional AI refinement:** connect a provider with your own key and explicitly review the text before sending. AI suggestions do not silently replace the local result.
- **Interface:** twelve languages, including Arabic RTL, and light, dark, or system-following themes.

<!-- topic:desktop -->
<!-- topic:web -->
## Desktop and Web

| Capability | Desktop | Web |
| --- | --- | --- |
| Input and output | Markdown, TXT, DOCX | Markdown, TXT, DOCX |
| Binary `.doc` | Local LibreOffice required | Not supported |
| Batch conversion | File queue | One file at a time |
| Cleaning | Full structured cleaner | Browser cleanup workflow |
| File limit | Depends on available system resources | 20 MiB per file |
| Word structure | Native tables, supported merged cells and OMML equations | Browser conversion may simplify Word objects; formulas are represented as text |
| AI refinement | Optional BYOK provider | Unavailable |
| Languages and themes | 12 languages; light, dark, system | 12 languages; light, dark, system |

The browser processes documents locally in a Web Worker; it does not upload files. Details and format boundaries are in the [conversion guide](docs/DOCUMENT_CONVERSION.md).

<!-- topic:download -->
## Download and quick start

Use the [Web workspace](https://sirizhao.github.io/CleanText-Studio/) without installing an app. Desktop downloads are published on [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest):

- Windows x64 installer and portable ZIP
- macOS Apple Silicon ZIP
- Linux x86_64 tar.gz
- Offline Web ZIP

Release **v2.5.5-r1** contains revisioned packages while the application version remains **2.5.5**. The original `v2.5.5` assets are separate. Download `SHA256SUMS.txt` from the same release and compare the package hash. Windows packages are unsigned; macOS packages are unsigned and not notarized.

For source development, use Python 3.12:

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

<!-- topic:privacy -->
## Privacy

Text cleanup and document conversion run locally. The Web workspace keeps selected files in the browser. Optional desktop AI refinement sends only the text you choose to the provider you configure after you review and confirm the request. Provider handling is governed by that provider's policies. API keys use the operating system credential store where supported, or can remain in session memory; keys are not written to ordinary settings JSON. See [AI and privacy details](docs/AI_PRIVACY.md).

<!-- topic:developer -->
## Developers and contributors

The desktop client is Python and PySide6. The static Web client uses TypeScript, Vite, and browser workers. Core source is in `src/cleantext_studio/`; browser source is in `web/src/`. Start with [development](docs/DEVELOPMENT.md), [architecture](docs/ARCHITECTURE.md), and [contributing](CONTRIBUTING.md).

Run the project checks with `ruff check .`, `mypy src`, and `python -m pytest`. In `web/`, use `npm ci`, `npm test`, `npm run build`, and `npm run e2e`.

<!-- topic:license -->
## Project

Licensed under the [MIT License](LICENSE). Read the [changelog](CHANGELOG.md), [security policy](SECURITY.md), [third-party licenses](THIRD_PARTY_LICENSES.md), and [third-party notices](THIRD_PARTY_NOTICES.md). Bug reports, focused fixes, documentation, and localization contributions are welcome.
