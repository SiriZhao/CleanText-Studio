# CleanText Studio Web

[Open the workspace](https://sirizhao.github.io/CleanText-Studio/) ·
[Download the v3.5.0 Web ZIP](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Web.zip) ·
[Compare Web and desktop](../docs/DOCUMENT_CONVERSION.md#desktop-and-browser-workspace)

Clean up copied text, convert Markdown, TXT and DOCX, or review a draft in
your browser. The app processes documents locally in Web Workers. You can
queue up to 100 files in File Conversion, with a 20 MiB limit per file.
Select a document to preview and export it.

## Try a Word export

Open [field-notes.md](../evaluation/showcase/field-notes.md?plain=1) in File
Conversion and export DOCX. Compare it with the [browser output](../reports/showcase/web-field-notes.docx?raw=1).
The Rust parser runs as WebAssembly and recovers the missing table divider.
The output contains a three-by-three table, the literal code `a|b` in one
cell and three editable Word equations. Review warnings for expressions
outside the supported subset, which fall back to text. Legacy binary `.doc`
input requires the desktop app and a local LibreOffice installation.

In **AI Writing**, edit a draft, compare changes and export the result.
In **Prompt Studio**, choose a template, fill in variables, check the
assembled prompt and save a revision. Use the [desktop app](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
to configure providers or run a model.

## Run the downloaded archive

In an empty directory, extract the ZIP into a folder named `CleanText-Studio`
so the file `CleanText-Studio/index.html` exists. From its parent directory, start a
local static server. For example, with Python 3 installed, run

```sh
python -m http.server 8000 --bind 127.0.0.1
```

Open [the local workspace](http://127.0.0.1:8000/CleanText-Studio/).
The bundle includes the runtime dependencies and expects the
`/CleanText-Studio/` path. Opening the HTML file directly skips this path.

Each build emits a same-origin `version.json` manifest. The page checks the
manifest after load and periodically while visible. A newer deployed build is
offered as a manual refresh. When the editor contains text, the notice asks the
user to export or copy it and withholds the immediate refresh action.

Language and Theme follow the system by default. Choose a language or theme
to keep that preference in this browser. Web and desktop support twelve
interface languages. Export documents before clearing site data.

## If the offline workspace fails to open

- **Directory listing or missing files.** Check the extracted folder name and
  open the address above with its trailing slash. Keep the local server running.
- **Only one file fails.** Try the [sample note](../evaluation/showcase/field-notes.md?plain=1),
  then check the format and size of your own file.
- **An export looks different.** Compare the [sample Word file](../reports/showcase/web-field-notes.docx?raw=1)
  with the [table and equation checks](../docs/examples/tables.md). Export a copy
  of the original before changing any settings.

See [where documents are saved](../docs/DATA_FLOW.md) and
[troubleshooting](../docs/TROUBLESHOOTING.md) for additional steps.
