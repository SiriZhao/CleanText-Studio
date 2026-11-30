# CleanText Studio Web

The Web workspace is a static TypeScript/Vite application. The hosted version
is available at [sirizhao.github.io/CleanText-Studio](https://sirizhao.github.io/CleanText-Studio/).

## Capabilities and limits

The browser accepts Markdown, TXT, and DOCX files up to 20 MiB each and
exports Markdown, TXT, or DOCX. It processes files locally in Web Workers;
cleanup and conversion do not upload their contents. The Web workspace
supports all twelve interface languages and light, dark, and system themes.

Binary `.doc` conversion requires the desktop application and a local
LibreOffice installation. Browser DOCX handling may simplify Word-specific
objects, and formulas are represented as text rather than native editable OMML
equations. Batch conversion and AI refinement are unavailable in the browser.
See [the capability matrix](../docs/DOCUMENT_CONVERSION.md).

## Local development

Use Node.js 24.14.0. From this directory:

```sh
npm ci
npm run dev
npm test
npm run build
npx playwright install chromium firefox webkit
npm run e2e
```

The build bundles runtime dependencies and project notices. GitHub Pages builds
from a published release tag and deploys `web/dist` under `/CleanText-Studio/`.
