# Phase 1 Merge Guide

This guide coordinates the product-experience worktree with the separate `feature/v3.0.0-intelligence` worktree. Do not merge the worktrees until both owners finish their own review and the Phase 1 interfaces are confirmed.

## Worktree boundaries

| Worktree | Branch | Base |
|---|---|---|
| Product experience | `codex/v3.0.0-product-experience` | `35ac288e037f76d446a0372d8d6b6a449b771707` (`v2.5.5-r1`) |
| Intelligence | `feature/v3.0.0-intelligence` | `f9820cbb6d8d304ec05a658f6f0d46932f60c7a6` (first parent of the Phase 1 implementation) |

On 2026-12-02 the intelligence worktree was clean at `85db61ce335d0334a65ba3855e6597d46f5158ca`. Its common ancestor with the product branch is `35ac288e037f76d446a0372d8d6b6a449b771707`. Integrate against the newer shared repository state to retain the documentation and workflow changes published between the two branch bases.

The product branch keeps the Python application runnable during migration. Its Phase 1-facing UI reports unavailable capabilities honestly and has no model response fixtures in production routes.

## Expected shared-file conflicts

Review these files explicitly because both workstreams may change their responsibilities.

| Area | Product experience | Phase 1 integration action |
|---|---|---|
| `web/src/App.tsx` | AI Writing, Prompt Studio, Settings, and navigation shell | Keep the shared shell and replace the pending AI workspace with the approved adapter |
| `web/src/platform.ts` and `web/src/intelligence-contract.ts` | Web and Tauri adapters and an optional intelligence interface | Bind the Phase 1 provider through that capability. Treat the existing Phase 1 `web/src/main.ts` view and the React product shell as two entry points during review. |
| `web/src/i18n-catalog.ts` and `src/cleantext_studio/i18n/translations/*.json` | Twelve-locale shared React catalog backed by the desktop catalogs | Merge new Phase 1 keys into every locale and rerun translation checks |
| `web/src-tauri/src/main.rs` | Fixed sidecar lifecycle, JSON Lines relay, native dialogs, and bounded requests | Add reviewed commands or events through the existing typed boundary |
| `web/src-tauri/python/bridge.py` | Protocol v1 cleanup, conversion, import, export, progress frames, and cancellation | Add AI operations only after the joint contract is accepted |
| `web/package.json` and `web/package-lock.json` | React, Tauri, Radix, Lucide, Motion, Vite, and tests | Reconcile dependency edits once, then regenerate the lockfile in one worktree |
| `assets/design-system/tokens.json` | Shared CleanText color, spacing, typography, and component tokens | Reuse the same tokens for model and generation surfaces |
| `web/e2e/workspace.spec.ts` | User-visible integration boundaries and desktop-required Web messaging | Replace pending-state assertions with real adapter behavior when the endpoint exists |
| `src/cleantext_studio/app.py`, `ui/workspace.py`, `cleantext-studio.spec`, README and privacy documentation | Qt compatibility, update and sponsorship entry points, and packaged design assets | Verify both sets of navigation, resource inclusion, and the supported release procedures. Resolve the README portal changes from main and the Phase 1 language entries at the same time. |

## Recommended integration order

1. Confirm both branches' merge bases, clean or preserved worktree changes, and final commits.
2. Review the intelligence backend's actual API definitions without renaming them prematurely.
3. Agree on `docs/architecture/PHASE1_INTEGRATION_CONTRACT.md` and update its schemas to match the backend.
4. Merge or cherry-pick the product React shell, design system, locale setup, and Tauri boundary first.
5. Adapt Phase 1 providers and model lifecycle through `IntelligenceAdapter` in `web/src/platform.ts`.
6. Add backend operations and event forwarding in Rust and Python as separate reviewable commits.
7. Connect AI Writing, Prompt Studio, and Settings after adapter contract tests pass.
8. Run the React, Python, Tauri, translation, and GUI suites together before resolving final integration conflicts.

## Validation after integration

Run `npm run typecheck`, `npm test`, `npm run build`, and `npm run e2e` from `web`. Run the complete Python suite with its configured 90% coverage gate, the existing GUI/i18n tests, Tauri `cargo check` and `cargo test`, and the sidecar integration tests. Confirm a real model can list, download, verify, load, generate, cancel, and release resources on Windows. Exercise the same shared React surfaces with the Web adapter and verify that local inference stays unavailable in the browser.

Rebuild Windows installers on a runner with a functional Windows Installer service and a compatible NSIS toolchain. Build macOS and Linux artifacts on native CI runners. Keep the existing PySide6 release workflow until the migration gates and rollback rehearsal pass.

## Release boundary

The product-experience preview is not a release of v3.0.0. Keep official branches, tags, GitHub releases, and Pages deployment unchanged until Phase 1, cross-platform packages, signing, regression coverage, and the final release audit are complete.
