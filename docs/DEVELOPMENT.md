# Development

The desktop application requires Python 3.12. The browser application uses
Node.js 24.14.0, as pinned by the continuous integration workflow.

## Desktop

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

The package version is defined in `src/cleantext_studio/version.py`. Run
`ruff check .`, `mypy src`, and `python -m pytest` for local checks. CI also
runs translation and visible-string audits, the frozen cleaning-output check,
security audit, coverage thresholds, conversion regressions, and platform
package builds. See `.github/workflows/ci.yml` for the authoritative commands.

## Web

From `web/`, run `npm ci`, then `npm run dev`. Run `npm test` for unit tests,
`npm run build` for type checking and a production build, and `npm run e2e`
for browser tests. Install the Playwright browsers with
`npx playwright install chromium firefox webkit`.

## Quality and contribution

Keep the established cleaning and conversion behavior intact unless a task
explicitly changes it. Add focused regression coverage for behavior changes.
Do not use live paid AI providers in tests; use the project mocks or a local
HTTP fixture. Read [contribution guidance](../CONTRIBUTING.md) before opening
a pull request.

For architecture and runtime boundaries, see [architecture](ARCHITECTURE.md).
For supported files and fidelity limits, see
[document conversion](DOCUMENT_CONVERSION.md). Build and release instructions
are in [release](RELEASE.md) and [Windows build](BUILD_WINDOWS.md).
