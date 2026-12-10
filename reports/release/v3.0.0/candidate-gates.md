# CleanText Studio v3.0.0 candidate gates

Status: `CANDIDATE_LOCAL`. No candidate branch, formal tag, or Stable Release has been created remotely.

## Locally verified

| Check | Result |
| --- | --- |
| Web TypeScript typecheck | PASS |
| Web production build | PASS |
| Vitest with one worker thread | PASS, 55 tests across 7 files |
| Release version consistency | PASS, Python, Web, Tauri, Cargo locks, installers, and 12 READMEs |
| Localized README quality | PASS, 12 pages |
| Translation catalogs | PASS, 12 catalogs and 897 base keys |
| Deterministic Prompt Studio evaluation | PASS, 152 of 152 cases |
| Linux and macOS verifier shell syntax | PASS, `bash -n` on both scripts |
| Windows lifecycle scripts | PASS, PowerShell AST parsing |
| Release, CI, and desktop-preview workflow YAML | PASS, parsed with the Web `yaml` dependency |
| AI Writing resize browser flow | NOT RUN locally, Playwright process creation returned `spawn EPERM` |
| Full Python suite and coverage | NOT VERIFIED locally, the available Python environments have missing or incompatible compiled dependencies |
| Screenshot quality check | NOT RUN locally, system Python has no `PIL` module |
| Native installer build and install lifecycle | NOT RUN locally |

## Exact local command evidence

- `npm.cmd run typecheck` and `npm.cmd run build` passed.
- `npm.cmd test -- --pool=threads --maxWorkers=1` passed 55 tests. The default process pool command `npm.cmd test -- --reporter=dot` could not start workers because the local environment returned `spawn EPERM`.
- `python scripts/check_release_versions.py`, `python scripts/check_readme_quality.py`, and `python scripts/check_translations.py` passed.
- `$env:PYTHONPATH='src'; python scripts/evaluate_intelligence.py` passed 152 of 152 cases.
- `bash -n web/scripts/verify-linux-deb.sh` and `bash -n web/scripts/verify-macos-dmg.sh` passed. The macOS verifier's `<<<` checks were changed to portable `printf | grep` after the local Bash parser rejected here-string syntax.
- PowerShell AST parsing passed for `verify-installer-lifecycle.ps1` and `verify-installer-relocation-safety.ps1`.
- Workflow YAML parsing passed for `ci.yml`, `release.yml`, and `unified-desktop-preview.yml` from the Web dependency environment.
- `python scripts/check_screenshot_quality.py` could not run because Pillow is absent. The shipped screenshots were visually inspected.

The full Python collection errors included an incompatible `pydantic_core` extension, missing `lxml` and Hypothesis extensions, and unavailable `pytest-cov` in system Python. GitHub Actions must provide the authoritative clean-environment result.

## Remote publication status

- Local candidate commit: `5713ca8` on `codex/v3.0.0-final`.
- GitHub `main` was read at `f9820cbb6d8d304ec05a658f6f0d46932f60c7a6`. The `v3.0.0` tag and release were absent at the last successful read.
- The network push approval review timed out twice. The authenticated GitHub Git Data write review also timed out. No remote candidate branch, pull request, or Actions run was created.
- No formal tag or Stable Release has been created.

## Required remote gates

- The pull request must pass CI, browser E2E, and the native Windows, macOS ARM64, and Ubuntu 24.04 desktop-preview jobs.
- Windows acceptance must install the release EXE, exercise a custom path and the protected-path recovery fixture, upgrade a SHA-256-verified v2.5.5-r1 payload, launch and smoke the installed app, uninstall, and reinstall.
- macOS acceptance must inspect the installed app and sidecar architectures, run the installed sidecar cleanup smoke, mount and install the DMG, launch and remove the app, preserve the data fixture, and pass the signing and notarization gate.
- Linux acceptance must inspect the DEB and installed x86_64 binaries, run the installed sidecar cleanup smoke, install and launch the package, preserve the data fixture, and remove the package.
- Release workflow execution remains tag-triggered. It creates a draft and publishes Stable only after its platform build, test, provenance, and Web jobs succeed. Create no `v3.0.0` tag until candidate review and the final default-branch gates pass.

## Remote recheck on 2026-12-09

- The repository default branch is protected `main`, currently at `f9820cbb6d8d304ec05a658f6f0d46932f60c7a6`, with the required `test` check.
- The connected GitHub account has repository admin and push permissions.
- No `codex/v3.0.0-final` branch, matching v3.0.0 pull request, `v3.0.0` tag, or `v3.0.0` release exists. No Actions run is associated with the candidate branch.

## Candidate push attempts on 2026-12-09

- The candidate clone initially had its `origin` set to the local recovery bundle. That push was rejected by Git as a bundle update and did not change remote state. The candidate clone's local `origin` is now the GitHub repository URL.
- Two non-forced GitHub push attempts through the elevated command path timed out in automatic permission review before Git ran. A default-sandbox retry could not connect to `github.com:443` through the configured local proxy. No remote ref was created or changed.
- The local candidate branch and verified recovery bundle remain available for a later authorized push. The candidate source commit is `5713ca8`, with subsequent local commits limited to release-gate evidence updates.

## Current public status on 2026-12-10

- The public [repository page](https://github.com/SiriZhao/CleanText-Studio) still shows version 2.5.5 on `main`. The [latest-release route](https://github.com/SiriZhao/CleanText-Studio/releases/latest) resolves to v2.5.5-r1, and the [pull request list](https://github.com/SiriZhao/CleanText-Studio/pulls) shows only the older PR #10. The v3.0.0 candidate has not been published.
- An attempted removal of the clean intelligence worktree removed its `.git` pointer but could not delete ignored files. The root repository now marks that directory `prunable`. `git worktree repair` cannot write `.git/worktrees` under the current read-only permission profile. An elevated repair attempt was not executed because automatic approval returned a 502 review-service error. The worktree directory contents remain present; do not manually recreate Git metadata or prune it without permission to write the common Git directory.

## Candidate implementation evidence

- Shared splitter implementation: `web/src/product/ResizableSeparator.tsx`.
- Browser interaction coverage: `web/e2e/workspace.spec.ts`.
- Windows installer recovery: `web/src-tauri/installer.iss` and `web/scripts/verify-installer-relocation-safety.ps1`.
- Linux package acceptance: `web/scripts/verify-linux-deb.sh`.
- macOS package acceptance: `web/scripts/verify-macos-dmg.sh`.
- Native runner workflows: `.github/workflows/unified-desktop-preview.yml` and `.github/workflows/release.yml`.
