# Translation guide

Desktop interface catalogs are in
`src/cleantext_studio/i18n/translations`. Add or update a UTF-8 JSON catalog,
preserve keys and placeholders, and run
`python scripts/check_translations.py` and
`python scripts/check_ui_language_consistency.py`.

The browser uses the shared catalog together with browser-only wording in
`web/src/web-locales.json`; `web/src/i18n.ts` declares its key order. Keep both
clients aligned when changing shared labels.

Do not translate user-authored document text, URLs, API keys, model names,
LaTeX, Markdown syntax, JSON keys, or enum identifiers. Check Arabic in RTL
layout. Use the [terminology glossary](TRANSLATION_GLOSSARY.md) for consistent
product language.

Localized README files are independently edited. Do not run machine
translation to generate them. See [README maintenance](README_CONTENT_SPEC.md).
