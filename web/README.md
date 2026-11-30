# CleanText Studio Web

**Open the Web workspace:** [CleanText Studio Web](https://sirizhao.github.io/CleanText-Studio/)

The Vite app bundles its dependencies with the static site. Documents are
processed in a Web Worker and are not uploaded. The browser supports Markdown,
TXT, and DOCX input, Markdown/TXT/DOCX output, and a bounded local cleaning
workflow. Legacy binary `.doc` conversion and native OMML export remain desktop
capabilities. Browser DOCX export represents formulas as text and may simplify
Word-specific structure. Web files are not uploaded; AI refinement is desktop-only.

The Language and Theme settings follow the system by default and remember
explicit selections. Web and desktop share 12 interface languages. Common labels
come from `src/cleantext_studio/i18n/translations/`; browser-only wording lives in
`web/src/web-locales.json` and its key order is declared in `web/src/i18n.ts`.

Run `npm ci`, `npm run dev`, `npm test`, and `npm run build` from this folder.
The build includes the project license and upstream notices. Run
`npx playwright install chromium firefox webkit` and `npm run e2e` for the
browser checks. GitHub Pages uses the generated `dist` directory under
`/CleanText-Studio/`.

See [Document conversion](../docs/DOCUMENT_CONVERSION.md) for the desktop
and browser capability matrix.
