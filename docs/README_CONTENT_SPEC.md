# README maintenance

The twelve root README files are independently maintained localizations.
Their section order, product facts, screenshot set, and release links follow
`docs/readme/locales.yml` and `docs/readme/release.yml`.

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
