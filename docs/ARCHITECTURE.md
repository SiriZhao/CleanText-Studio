# Architecture

This overview describes the [v3.5.0 source tree](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0). [Explore the published examples](README.md) to try it with the shipped application.

Since v3.0.0 the shipped product is one React/TypeScript workspace UI running
in two shells: the desktop app embeds it in a Tauri 2 (Rust) host that reaches
the Python engine through a JSON Lines sidecar, and the Web client runs the
same interface against browser workers alone. The historical PySide6 desktop
(python -m cleantext_studio.main) remains in the tree for core regression
coverage and is not the shipped desktop entry. Both shells share product
concepts and translation catalogs while keeping platform-specific file
handling separate.

## Shared structure scanner in 3.5.0

[Data flow, coordinate system and ownership](architecture/structure-core.md) cover the new Rust library, WASM module and their two host adapters. [CLI and local MCP](AUTOMATION.md) share the desktop processing services. Python remains responsible for the canonical document tree on desktop. Browser preview and Web export share Markdown tokens and use the same Rust table regions. The complete parsers are still different.

## Desktop processing

`cleantext_studio.cleaners` contains the text-cleaning pipeline.
`cleantext_studio.models` holds sessions and structured document data.
`cleantext_studio.document` implements the document tree and DOCX adapters and
renderers; importers and exporters handle file formats. The conversion API is
exposed through `cleantext_studio.converters.DocumentConverter`.

DOCX input is read into a canonical `DocumentTree` containing supported body
order, paragraphs, lists, hyperlinks, tables, merged-cell information,
formulas, and source metadata. A text projection supports editing. If it has
not been edited, the original tree can continue through processing and Word
export. Editing invalidates the tree and returns the document to the normal
text parsing path.

The Python preview and DOCX renderer consume the same tree. React preview uses a text projection and shared browser parser, so inspect exported Word structure separately. Supported Word
table spans are represented by coordinates and merge state. Supported OMML is
imported into the formula AST and can be exported as native Word equations;
unsupported content remains visible with diagnostics.

The legacy Qt interface dispatches longer work to workers and returns results
through signals; workers do not update widgets directly. In the shipped desktop
app the Tauri host owns the sidecar process, streams JSON Lines requests, and
pushes results into the React UI. Theme and localization
services are in `ui`, `ui/theme`, and `i18n`.

## Browser processing

`web/src` contains the browser workspace. Vite builds a static site with a
repository Pages base path. Document parsing and generation run in Web Workers.
Mammoth reads DOCX, Marked parses Markdown, and DOMPurify sanitizes rendered
HTML. Browser file handling has a 20 MiB per-file limit. The browser workflow
does not use the desktop LibreOffice bridge or desktop AI provider layer.

The browser and desktop interfaces expose twelve locales. Shared wording is
maintained in the Python translation catalogs; browser-specific strings and
their key order are maintained in `web/src/web-locales.json` and
`web/src/i18n.ts`.

## Optional AI layer

The desktop AI layer is isolated under `llm`. UI code depends on the provider
interface; configured providers adapt vendor SDKs to a common request and
response contract. Requests are explicit, bounded, and confirmed by the user.
Responses are parsed against schemas and presented for comparison before
acceptance. Local cleanup and conversion do not require this layer.

See [document conversion](DOCUMENT_CONVERSION.md) for format limits,
[development](DEVELOPMENT.md) for contributor workflows, and
[privacy](PRIVACY.md) for data handling.
