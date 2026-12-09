# CleanText Studio Web

**Open the Web workspace:** [CleanText Studio Web](https://sirizhao.github.io/CleanText-Studio/)

The current tree is an unreleased v3.0.0 source candidate. Web build
verification and cross-platform acceptance are pending. Published downloads
use the [latest GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest).

The Vite app bundles its dependencies with the static site. Documents are
processed in a Web Worker and are not uploaded. The browser supports Markdown,
TXT, and DOCX input, Markdown/TXT/DOCX output, and a bounded local cleaning
workflow. Legacy binary `.doc` conversion and native OMML export remain desktop
capabilities. Browser DOCX export represents formulas as text and may simplify
Word-specific structure. The browser supports AI Writing composition and export, and Prompt Studio assets, variables, static checks, versions and workflow exports. Model inference and provider setup use the desktop application.

Each build emits a same-origin `version.json` manifest. The page checks the
manifest after load and periodically while visible. A newer deployed build is
offered as a manual refresh. When the editor contains text, the notice asks the
user to export or copy it and withholds the immediate refresh action.

The Language and Theme settings follow the system by default and remember
explicit selections. Web and desktop share 12 interface languages from
`src/cleantext_studio/i18n/translations/`. The React catalog loads the selected
locale on demand through `web/src/i18n-catalog.ts`.

Run `npm ci`, `npm run dev`, `npm test`, and `npm run build` from this folder.
The build includes the project license and upstream notices. Run
`npx playwright install chromium firefox webkit` and `npm run e2e` for the
browser checks. The end-to-end command builds the Web application and serves it through Vite Preview. GitHub Pages uses the generated `dist` directory under
`/CleanText-Studio/`.

See [Document conversion](../docs/DOCUMENT_CONVERSION.md) for the desktop
and browser capability matrix.

Build and install the desktop candidate using the steps in the [Product Completion guide](../docs/product/PRODUCT_COMPLETION_GUIDE.md).

The candidate Web package plan uses the filename
CleanText-Studio-v3.0.0-Web.zip. This is a planning format and does not identify
a published asset. The candidate desktop plan is documented in the [English
release notes](../docs/release/v3.0.0.en.md).
