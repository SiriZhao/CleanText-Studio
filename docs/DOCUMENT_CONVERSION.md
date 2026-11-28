# Document conversion

CleanText Studio v2.5.0 has two explicit workflows.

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
`libreoffice` executable in headless mode. Macros and external links are never
executed or fetched. Install LibreOffice using your platform package manager
when legacy Word input is needed. The browser workspace labels `.doc` as
desktop-only because a static site has no safe local Office converter.

## Desktop and browser workspace

| Capability | Desktop | Browser |
| --- | --- | --- |
| Markdown, TXT, DOCX input | Supported | Supported, up to 20 MiB per file |
| Markdown, TXT, DOCX output | Supported | Supported |
| Legacy Word binary DOC input | Local LibreOffice bridge | Desktop only |
| Markdown presets | Faithful, smart structure, Agent-ready | Faithful, smart structure, Agent-ready |
| Text cleaning | Full structured cleaner | Basic Markdown cleanup |
| Batch conversion | File queue | One document at a time |
| Word equations | Supported OMML through the shared formula AST | Import may flatten equations. Export preserves LaTeX as text |
| Word tables | Native tables and supported merged cells | Pipe tables and sanitized HTML fallbacks on import. Export supports Markdown pipe tables |
| Images | Conversion may omit image resources and report a diagnostic | Available descriptions with export diagnostics |
| Interface languages | Twelve, including Arabic with RTL | English and Simplified Chinese |
| Processing | Local conversion. Separate AI refinement uses explicit BYOK | Local browser processing |

The desktop uses the Python DocumentTree and math pipeline. The browser builds
with Vite and runs document parsing and Word generation in a Web Worker.
Mammoth reads Word, Marked parses Markdown, and DOMPurify sanitizes preview
HTML. The browser bundles its runtime dependencies with the site.

Review conversion diagnostics for unsupported Word objects, images, and
equations. For instructions with paths and commands, put literal examples in
fenced code blocks and use a language identifier where available.
