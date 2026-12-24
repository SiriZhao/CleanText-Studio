# Document conversion

This matrix describes the 3.5.0 source build. See the [worked example](showcase.md) and [processing contract](architecture/structure-core.md).

## Text Cleaning

Text Cleaning removes presentation residue from copied or AI-assisted text. It
keeps formulas, code, tables, and the recovered structure protected while
producing a readable text projection.

## Document Conversion

Document Conversion preserves semantic structure and chooses a target format.
The Python API is available through `cleantext_studio.converters.DocumentConverter`.

| Source | Markdown | TXT | DOCX |
| --- | --- | --- | --- |
| TXT | Yes | Yes | Yes |
| Markdown | Yes | Yes | Yes |
| DOCX | Yes | Yes | Yes |
| DOC | Yes, via LibreOffice | Yes, via LibreOffice | Yes, via LibreOffice |

The converter never sends document content to a model or external service.
Markdown and TXT output is UTF-8. Complex merged tables use an HTML table
fallback in Markdown and produce a diagnostic warning. Unsupported Word
features such as some headers, text boxes, comments, fields, and footnotes are
reported as limitations instead of being silently discarded.

### Legacy `.doc`

`.doc` is detected as an OLE Compound File binary document. It is not treated
as a renamed `.docx`. Desktop conversion uses a local `soffice` or
`libreoffice` executable in headless mode. Use only trusted legacy files with an up-to-date local installation. Install LibreOffice using your platform package manager
when legacy Word input is needed. The browser workspace labels `.doc` as
desktop-only because a static site has no safe local Office converter.

## Desktop and browser workspace

| Capability | Desktop | Browser |
| --- | --- | --- |
| Markdown, TXT, DOCX input | Up to 20 MiB per file | Up to 20 MiB per file |
| Markdown, TXT, DOCX output | Supported | Supported |
| Legacy Word binary DOC input | Local LibreOffice bridge | Desktop only |
| Markdown presets | Faithful, smart structure, Agent-ready | Faithful, smart structure, Agent-ready |
| Text cleaning | Full structured cleaner | Local Markdown cleanup with shared Rust/WASM table recovery |
| File Conversion queue | Up to 100 files | Up to 100 files |
| Word equations | Supported OMML through the shared formula AST | Supported subset through MathML/OMML. Review fallback warnings |
| Word tables | Native tables and supported merged cells | Pipe tables and sanitized HTML fallbacks on import. Export supports Markdown pipe tables |
| Images | Conversion may omit image resources and report a diagnostic | Available descriptions with export diagnostics |
| Interface languages | Twelve, including Arabic with RTL | Twelve, including Arabic with RTL |
| Processing | Local conversion. AI Writing runs and model actions are separate, explicit steps | Local browser processing. Model setup and inference are desktop features |

Both workspaces let you select a queued document to review and export.
To convert a list of files in one command, use [`cts batch`](AUTOMATION.md#cli).

The desktop uses the Python DocumentTree and math pipeline. The browser builds
with Vite and runs document parsing and Word generation in a Web Worker.
An OMML adapter and Mammoth read Word, Marked parses Markdown, and DOMPurify sanitizes preview
HTML. The browser bundles its runtime dependencies with the site.

Review conversion diagnostics for unsupported Word objects, images, and
equations. For instructions with paths and commands, put literal examples in
fenced code blocks and use a language identifier where available.

Released package names and download formats are recorded in the
[Chinese-first release notes](../release-notes.md). Published downloads use the
[latest GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest).
