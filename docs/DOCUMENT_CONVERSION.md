# Document conversion

CleanText Studio separates text cleanup from format conversion. Conversion
uses a structured document representation so headings, lists, links, tables,
and supported formulas are not needlessly flattened between input and output.

## Supported formats

| Input | Markdown | TXT | DOCX |
| --- | --- | --- | --- |
| TXT | Yes | Yes | Yes |
| Markdown | Yes | Yes | Yes |
| DOCX | Yes | Yes | Yes |
| Binary DOC | Desktop only, via local LibreOffice | Desktop only, via local LibreOffice | Desktop only, via local LibreOffice |

Markdown and TXT files use UTF-8. The Python API entry point is
`cleantext_studio.converters.DocumentConverter`. Conversion does not send
document content to a model or external conversion service.

## Desktop and Web

| Capability | Desktop | Web |
| --- | --- | --- |
| Markdown, TXT, DOCX input and output | Supported | Supported |
| Binary `.doc` | Local LibreOffice required | Not supported |
| Batch conversion | File queue | One file at a time |
| File size | Available system resources | 20 MiB per file |
| DOCX tables | Native tables and supported merged cells | Imported tables are normalized; export uses Markdown table structure |
| Word equations | Supported OMML is imported and exported as editable equations | Browser conversion represents formulas as text |
| Unsupported Word features | Diagnostics identify content that may not round-trip | Browser parsing may simplify Word-specific objects |
| AI refinement | Separate, optional, user-configured provider | Not available |
| Interface languages | 12, including Arabic RTL | 12, including Arabic RTL |
| Theme | Light, dark, or system | Light, dark, or system |

The Web app parses and exports documents in browser workers. The browser file
limit is enforced before import. Files are not uploaded by the conversion
workflow.

## Conversion behavior and limits

DOCX import reads the document structure into a shared tree. If the text
projection remains unchanged, cleaning can retain the source tree for preview
and Word export. Editing that projection invalidates the imported tree; the
edited text then follows the regular parsing path.

Supported merged cells are represented in the document model and exported as
Word grid and vertical merge properties. Markdown cannot express every merged
table shape; complex tables can use an HTML table fallback and include a
diagnostic. Images and unsupported Word objects, including some headers, text
boxes, comments, fields, and footnotes, may not round-trip. Review diagnostics
and the exported document before relying on those elements.

Supported LaTeX and Word OMML expressions use the formula parser and editable
Word equation export. Unsupported or malformed expressions remain readable
and are reported; they may need manual review. The Web client does not provide
the desktop OMML round-trip path.

## Legacy binary `.doc`

The desktop app recognizes `.doc` as a binary OLE document rather than a
renamed `.docx`. Conversion uses a locally installed `soffice` or `libreoffice`
executable in headless mode. Macros are not run and external links are not
fetched. Install LibreOffice separately when this input format is needed. A
static browser app cannot provide this local desktop bridge.

For user workflows, see the [user guide](USER_GUIDE.md). Implementation
details are in [architecture](ARCHITECTURE.md); privacy boundaries are in
[AI privacy](AI_PRIVACY.md) and [privacy](PRIVACY.md).
