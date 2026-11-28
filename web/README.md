# CleanText Studio Web

**Use the v2.5.0 workspace online:** [CleanText Studio Web](https://sirizhao.github.io/CleanText-Studio/)

The Vite app bundles its dependencies with the static site. Documents are
processed in a Web Worker and are not uploaded. The browser supports Markdown,
TXT, and DOCX input, Markdown/TXT/DOCX output, and a bounded local cleaning
workflow. Legacy binary `.doc` conversion and native OMML export remain desktop
capabilities. Browser DOCX export keeps unsupported images and formulas visible
as diagnostics instead of silently claiming a lossless conversion.

Run `npm ci`, `npm run dev`, `npm test`, and `npm run build` from this folder.
The build includes the project license and upstream notices. Run
`npx playwright install chromium firefox webkit` and `npm run e2e` for the
browser checks. GitHub Pages uses the generated `dist` directory under
`/CleanText-Studio/`.

See [Document conversion](../docs/DOCUMENT_CONVERSION.md) for the desktop
and browser capability matrix.
