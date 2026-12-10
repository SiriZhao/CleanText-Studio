# README maintenance

The twelve root README files are independently maintained localizations.
Their section order, product facts, screenshot set, and release links follow
`docs/readme/locales.yml`, `docs/readme/release.yml`, and the capability
baseline in `docs/readme/product-facts.md` (single source of truth for every
product claim; update it first when capabilities change).

Every page carries the same 21 `<!-- topic:... -->` sections in order:
product, toc, whats-new, why, features, showcase, desktop, web, download,
getting-started, scenarios, conversion, examples, privacy, architecture,
quality, faq, contribute, developer, limitations, license. The features
section keeps five `###` workspace subsections, the desktop/web matrix keeps
at least twelve table rows, all four release asset filenames appear verbatim
in the download section, the developer section leads with the Tauri commands
(`npm run dev`, `npm run tauri:dev`), and the legacy PySide6 entry stays
labelled as legacy wherever it is mentioned. Localized pages reuse the eleven
authentic `assets/screenshots/current/v3-*.png` captures with translated alt
text and honest Web-build captions. Once `release_status` is `stable`, words
like the per-locale candidate label must not appear outside the release
block.

Do not generate or machine-translate localized prose. Update reviewed pages
directly, then run:

```powershell
python docs/readme/sync_release.py
python scripts/check_readme_quality.py
python scripts/check_screenshot_quality.py
python -m pytest tests/docs
```

The release synchronizer is offline and deterministic. It updates only the
explicit release block and release links. Product claims belong in the relevant
user, conversion, architecture, or privacy documentation and must match the
implemented desktop and browser behavior.
