# Project cleanup audit

Reviewed: 2026-07-22
Scope: repository-structure cleanup only. No application, cleaner, exporter,
formula, UI, test, or version source is changed by this work.

## Evidence collected before cleanup

- Repository: `SiriZhao/CleanText-Studio`, branch `main`.
- Git status was clean before the audit started.
- `git ls-files` was captured locally in `tracked-files.txt` for this audit and
  is removed at the end because it is a generated working file.
- The release and CI workflows consume `dist/release/*` during a build; they
  do not consume local `dist/logs`, `dist/verification`, `dist/portable`, or
  the root-level build logs.
- README and quality checks use the v1.5.2 showcase set. Historical screenshot
  directories are retained as archive material, not used as current product
  assets.

## Classification and plan

| Class | Source | Git tracked | Build / CI / Release use | Planned action |
| --- | --- | ---: | --- | --- |
| Keep | `src/`, `tests/`, `scripts/`, `.github/`, active `docs/`, `assets/icons/`, `assets/branding/`, README and license files | yes | yes | Keep unchanged |
| Keep | `dist/release/v1.5.2/` Portable ZIP, Setup EXE, `SHA256SUMS.txt` | no | Release hand-off | Keep as the sole local release payload |
| Archive | root `build*-*.log`, `pip-*.log`, `setup-*.log`, `checks.log`, `v101*`, `v110*`, `v111*`, `v120*`, `v122*` | no | no | Move to the local build archive |
| Archive | root duplicate v1.5.2 ZIP and EXE, `build/`, `dist/portable*`, `dist/CleanText Studio/`, `dist/logs/`, `dist/readme-logs/`, `dist/translation-logs/`, `dist/verification/` | no | no | Move to the local build archive |
| Archive | `.coverage`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, generated `tracked-files.txt` | no | no | Move to ignored local archive; reproducible caches / audit scratch data |
| Archive | historical screenshot directories `assets/screenshots/v1.4.2/`, `v1.5.0/`, `v1.5.1/` and obsolete root screenshot duplicates | yes | no after documentation references are updated | Move to `archive/old-screenshots/` |
| Archive | historical cleanup and screenshot audit reports for v1.4.2–v1.5.1 | yes | no | Move with `git mv` to `docs/archive/audits/` |

## Safety gates

1. The current v1.5.2 release artifacts remain in `dist/release/v1.5.2/` and
   are not moved or deleted.
2. Documentation references are updated before historical screenshots move.
3. Tracked historical material is moved with `git mv`, preserving history.
4. Ignored generated material moves locally into ignored archive folders; it is
   not accidentally staged by `git add .`.
5. Tests and documentation asset checks run after cleanup. Caches created by
   those checks are returned to the ignored local archive before committing.

## Actions completed

- Archived 26 root-level build, setup, pip, and check logs, duplicate root
  v1.5.2 binaries, local build output, extracted portable packages,
  translation/readme logs, verification evidence, reproducible caches, and the
  audit's tracked-file listing in a machine-local build archive outside the
  repository. This preserved the data while freeing the full E: volume for
  validation; no source-controlled file was moved there.
- Moved tracked historical screenshots to `archive/old-screenshots/` and old
  audit reports to `docs/archive/audits/`; the active v1.5.2 assets remain in
  `assets/screenshots/v1.5.2/`.
