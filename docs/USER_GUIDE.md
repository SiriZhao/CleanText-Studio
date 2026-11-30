# User guide

CleanText Studio has separate **Text Cleaning** and **Document Conversion**
workspaces. The sidebar switches between them while keeping the open work
available.

## Clean text

1. Paste text or open a TXT, Markdown, or DOCX file.
2. Choose a cleanup preset and adjust paragraph, line-break, list, and URL
   options as needed.
3. Run cleanup, then inspect the result in text or structured preview mode.
4. Edit, undo, restore, or copy the result; export when it is ready.

The source remains available while you work. Changing the source marks the
previous result as out of date. Editing the result marks it as manually
changed. The structured preview displays document blocks such as headings,
lists, tables, links, and supported formulas.

For DOCX input, an unchanged text projection can keep the imported document
tree through cleanup and Word export. Editing the projection invalidates that
tree so stale structure is not reused. Unsupported Word objects and formulas
are shown in diagnostics for review.

## Convert documents

Open the **Document Conversion** workspace, add a Markdown, TXT, or DOCX file,
choose a target format and preset, then review the conversion summary before
export. The Agent-ready Markdown preset keeps instructions, code blocks, and
paths intact rather than asking an AI service to rewrite them.

The desktop app also accepts binary `.doc` files when LibreOffice is installed
locally. The browser version supports files up to 20 MiB and converts one file
at a time. See the [format matrix and fidelity notes](DOCUMENT_CONVERSION.md).

## Settings, language, and theme

Choose **Settings** in the sidebar to set the interface language and theme.
Both default to the system setting and remember an explicit choice. Twelve
languages are available, including Arabic with right-to-left layout. Theme
options are light, dark, and system.

## Optional AI refinement

AI refinement is separate from local cleanup and is available in the desktop
app. Configure a provider, endpoint, model, and your API key in Settings. When
you request refinement, review the text size, sensitive-information notice,
and other request details, then confirm before sending. The returned
suggestion does not replace the local result until you review and accept it.

The provider receives the text included in the confirmed request. Its handling
is governed by that provider's terms and privacy policy. See
[AI privacy](AI_PRIVACY.md) and [API configuration](API_CONFIGURATION.md).

## Export

- **TXT:** UTF-8 text without rich document objects.
- **Markdown:** structured headings, lists, links, code, and tables where
  representable.
- **DOCX:** Word document with native tables and supported editable equations.
- **Binary DOC:** desktop conversion through local LibreOffice.

Review conversion diagnostics and open important exported documents in the
target application. See [conversion limits](DOCUMENT_CONVERSION.md).
