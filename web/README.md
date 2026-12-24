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

The Language and Theme settings follow the system by default and remember
explicit selections. Web and desktop share 12 interface languages from
`src/cleantext_studio/i18n/translations/`. The React catalog loads the selected
locale on demand through `web/src/i18n-catalog.ts`.

## Build from source

These steps apply to the [v3.5.0 source archive](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0). Start in its `web/` directory. The default branch contains the user guide and release links.

Install Node.js 24 and stable Rust. From `web/`, add the WebAssembly target,
install the locked dependencies and start Vite.

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev
```

After stopping the development server, run the tests and build the site.

```sh
npm test
npm run build
npx playwright install chromium firefox webkit
npm run e2e
```

The build writes the app, license and dependency notices to `dist/`.
The end-to-end tests rebuild the site and serve it through Vite Preview.
See the [development guide](../docs/DEVELOPMENT.md) for the Tauri desktop
build and the [release notes](../docs/release/v3.5.0.en.md) for platforms
and installation details.
