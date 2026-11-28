# CleanText Studio v2.5.0

CleanText Studio v2.5.0 is the Document & Markdown Studio release for humans and AI agents.

## Highlights

- Fixed the HTML table and body-text mixed-layout regression. Detected table regions now remain lossless in source order.
- Fixed duplicate ordered-list labels in semantic preview and Word export.
- Added deterministic conversion APIs for TXT, Markdown, DOCX, and real binary DOC input through a locally installed LibreOffice bridge.
- Added faithful, smart-structure, and Agent-ready Markdown presets.
- Added a static browser workspace under `web/` for local Markdown/TXT cleaning and Markdown/DOCX workflows.
- Added conversion diagnostics for merged-table HTML fallbacks and desktop-only DOC support.
- Added generated runtime license inventories and release-time filters for GPL-only Qt modules.

## Release targets

| Platform | Architecture | Status |
| --- | --- | --- |
| Windows | x86_64 | Setup and portable CI targets |
| macOS | arm64 | Unsigned ZIP CI target |
| Linux | x86_64 | Standalone tar.gz CI target |
| Web | Static GitHub Pages | Release-tag deployment target |

The macOS artifact is unsigned and not notarized because no Apple Developer
certificate is configured. The browser workspace does not claim binary `.doc`
conversion. Install LibreOffice locally for `.doc` input in the desktop app.

## Privacy

Document processing is local by default. The desktop AI BYOK path is explicit
and uses credentials configured by the user. The Web workspace sends no document
content to a server and does not require registration, telemetry, or an API key.
