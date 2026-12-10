# CleanText Studio v3.0.0-rc.1 UI and usability acceptance

Review date: 2026-12-07

> Current Chromium regression and native WebView2 evidence are recorded in the RC1 test matrix and reports/evidence/v3-rc1-validation-20261207-r34/. The latest isolated Python GUI evidence is under reports/evidence/v3-rc1-validation-20261207-r35/python-gui/. Historical model runs retain their executable hashes below.

## Current verification update

The current Chromium production assets passed 19/19 end-to-end cases in installed Chrome. The no-bundle Windows executable used for native acceptance is SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc. Its serial isolated WebView2 run passed structured text cleanup, pointer and keyboard divider resizing with draft retention, and Prompt Studio preview, save, and reopen. AI inference was not run.

Native clipboard copy and paste did not complete in the latest r34 run. The preflight, Tauri write, and read calls failed, while the run had no page or console errors. This remains PARTIAL in reports/evidence/v3-rc1-validation-20261207-r34/native-non-ai/.

## Design basis

The work continues the established Text cleanup workspace language, shared design tokens, and existing compact controls. The reviewed layouts group controls around their content and give AI Writing one generation action for the current task. Prompt Studio keeps asset discovery in its library, prompt editing in the central workspace, and selected template fields in the inspector.

The review covered the Text cleanup, File conversion, AI Writing, Prompt Studio, Settings and About entry points, model setup, sponsor and update dialogs, current release WebView2 states, and existing browser screenshots. It focused on the main task path, control grouping, responsive layouts, output actions, state feedback, and source-content retention.

## Focused layout specification

- **AI Writing** follows source text → choose one writing task → generate → review the result → copy, apply, or export. Keep the five common writing tasks together as one compact, related control group, place less frequent tools in “More tools,” show only the selected task's options, and keep one generation action. Keep model readiness and configuration together in the workspace header. Source actions stay with the source pane and result actions stay with the result pane. The shared divider remains a thin visual line with a larger keyboard-accessible hit area.
- **Prompt Studio first use** follows task description → scenario template → optional preview → use template. “Start with a blank prompt” remains a secondary action. The quick-start card uses a single vertical content flow, with the objective and template fields side by side only inside their field group when there is room. At narrow widths, those fields stack. The asset library, editor, and inspector keep their existing roles.
- **Acceptance sizes** include 1280×720, 1920×1080, a 1453×865 CSS viewport matching the captured 2906×1730 desktop surface at 2× scale, and 390×844. Check that objective text remains readable, template selection stays usable, the page has no horizontal overflow, and the template action opens an editable asset without losing the brief.

## AI Writing

The primary path is enter source text, choose a writing operation, generate, review the result, then copy, apply, or export. Common operations stay in a compact group. Less frequent operations and advanced controls have separate entry points. Style fields appear with the selected style operation. Source actions remain beside the source pane, result actions remain beside the result pane, and generation uses one primary control.

The source and result panes use the shared low-profile divider behavior. The thin visible divider stays separate from its wider pointer target. Current Chromium end-to-end tests and the r33 isolated WebView2 run verified pointer and keyboard resizing, reset, draft retention, and narrow layout. The current executable SHA-256 is b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc. Native generation, Diff selection, and Apply passed on an earlier executable. Current-binary inference remains unverified.

Current native evidence is in reports/evidence/v3-rc1-validation-20261207-r34/native-non-ai/native-ai-writing-resize.png. This native screenshot uses the test window size. Browser viewport evidence is in reports/screenshots/v3-rc1/.

## Prompt Studio

The asset library owns search, asset creation, recent items, and favorites. The central editor groups template tabs, structured/source/preview modes, target platform, and the rendered prompt. The inspector presents the selected field details and advanced template controls. Model selection remains at the workspace level. Narrow-panel option labels no longer break into individual words.

The 2026-12-05 native run reached the template workspace, compared saved versions, exercised long-prompt optimization and version recovery, added project attachments, and completed an 8-flow suite on executable SHA 8cb2e8b366ec1037836c8a247e8b1410eb1a44b4cfbc0714a45271eff9731c3a. On the next executable, SHA b32a11dc6cf2f2bc39d109dcb59ea7af7822865895e29547df773788888af64f, Prompt Studio version comparison passed, but attachment objective optimization remained in Generating and returned no candidate within 90 seconds. The r33 executable passed native prompt creation, version save, and reload persistence without AI inference. Copy and paste failed in the Windows session. The latest native evidence is reports/evidence/v3-rc1-validation-20261207-r34/native-non-ai/native-prompt-studio-reopened.png.

## Current native task walkthrough

The last full Windows WebView2 AI pass completed eight scenarios against isolated application configuration and cached model data. That pass used executable SHA 8cb2e8b366ec1037836c8a247e8b1410eb1a44b4cfbc0714a45271eff9731c3a. The next executable completed four scenarios before the attachment optimization timeout. The current r33 executable SHA b569ddca passed native cleanup, AI Writing pane resizing, and Prompt Studio save and reload without model inference. Clipboard copy and paste failed.

| User task | Last full native result, prior executable SHA `8cb2e8b3…` |
|---|---|
| Load the built-in sample and clean it before loading a model | **PASS** |
| Load Qwen 3.5 2B offline | **PASS** |
| Rewrite natural-language input, compare the Diff, and apply a selected change | **PASS** |
| Compare saved Prompt Studio versions | **PASS** |
| Run a Prompt Studio evaluation against two local models | **PASS** |
| Compress a long prompt and recover a saved version | **PASS** |
| Attach project context, optimize the prompt, and recover a version | **PASS** |
| Keep text cleaning responsive while real inference streams | **PASS** |

The previous passing executable and its 8-flow record are identified in `reports/evidence/v3-rc1-performance/current-native-e2e-20261205-r3.json`. The later executable's partial run and timeout are in `reports/evidence/v3-rc1-performance/current-native-e2e-20261206-attempt1.json`. The current no-model run results are in `reports/evidence/v3-rc1-native-non-ai-20261206/native-functional-check.json`.

## Browser and responsive review

- At 390 by 844, AI Writing groups the model state and common operations, gives Generate its own clear action, retains the draft, fits the pane layout, and provides Focus mode. Current Chromium and native WebView2 checks passed pointer and keyboard resizing and draft retention.
- At 1280 by 720, Prompt Studio keeps the Include this section and Required labels on one line. The current Chromium suite completed 19 of 19 cases. The latest native screenshots are in reports/evidence/v3-rc1-validation-20261207-r34/native-non-ai/.
- At 1280 by 820, the current Chrome production preview keeps Text cleanup and File conversion titles on one line. Screenshots are [`text-cleanup-title-1280x820.png`](screenshots/v3-rc1/text-cleanup-title-1280x820.png) and [`file-conversion-title-1280x820.png`](screenshots/v3-rc1/file-conversion-title-1280x820.png). The focused check metadata is `reports/evidence/v3-rc1-ui/desktop-heading-layout-20261206.json`.
- At 1920 by 1080, the source screenshot shows the established cleanup workspace proportion and control scale.

Current Chromium results include the full 19-case suite. Browser and native checks do not cover every accessibility and error state at all display scales.

## Page and state matrix

| Area | Status | Evidence and remaining work |
|---|---|---|
| Text cleanup | **PASS, TARGETED** | Current native sample cleanup and source benchmark parity passed. Full keyboard, empty/error recovery, and locale coverage remain open. |
| AI Writing | **PARTIAL, CURRENT BROWSER PASS** | Responsive layout and pane resizing pass in the current browser suite. Native generation, Diff, and Apply passed on an earlier executable. Current-binary inference, provider, and cancellation flows remain open. |
| Prompt Studio | **PARTIAL, CURRENT BROWSER PASS** | Current browser scenarios validate asset tasks without inference. An earlier native executable timed out during attachment objective optimization. The current native executable has no completed AI task run. Full template CRUD and import/export matrix remains open. |
| File conversion and DOCX | **PARTIAL** | Current round-trip benchmark preserved headings and tables. The final installer-linked open, edit, and save path was not tested. |
| Settings, About, model setup, update, and sponsor dialogs | **PARTIAL** | Model setup and offline loading passed. Every update, dialog recovery, and network result state was not revisited on the current executable. |
| Chinese, English, other locales, RTL, and themes | **PARTIAL** | Current browser screenshots and selected native flows pass. The full twelve-locale, RTL, and light/dark/system matrix is incomplete. |
| Keyboard access, accessibility, minimum size, and high DPI | **NOT VERIFIED AS A FULL MATRIX** | The current native task runner does not exercise every focus order, divider keyboard operation, display scale, or minimum-size layout. |

## Acceptance result

**PARTIAL.** Current Chromium and native WebView2 checks verify AI Writing resizing and draft retention, Prompt Studio template creation and reload recovery, and the browser's broader workspace task paths. Native clipboard copy and paste failed in the r34 run. Native AI inference, independent first-use study, complete Windows display-scale and accessibility coverage, and installer-linked task acceptance remain open. The browser suite passed on Chromium. Firefox and WebKit results remain pending.

## 2026-12-07 r33 native UI update

The serial current-binary WebView2 walkthrough passed structured cleanup, AI Writing pointer and keyboard divider resizing with draft retention, and Prompt Studio preview, save, and reopen. Screenshots and JSON are under reports/evidence/v3-rc1-validation-20261207-r33/native-non-ai/. Clipboard copy and paste failed after a separate Windows clipboard preflight also failed. Current-binary AI generation and complete accessibility and high-DPI coverage remain open.

## 2026-12-07 r34 native UI update

The r34 run repeated the three current-executable flows with the same binary hash. Structured cleanup, AI Writing pointer and keyboard divider resizing with retained draft, and Prompt Studio preview, save, and reopen passed. The UI screenshots are `reports/evidence/v3-rc1-validation-20261207-r34/native-non-ai/native-cleaning-sample.png`, `native-ai-writing-resize.png`, and `native-prompt-studio-reopened.png`.

The screenshots show the live Windows WebView2 interface. The AI Writing screen has no installed model selected, so Generate is disabled. Native clipboard write and read again returned `ClipboardOccupied`. The error does not establish which process or operation prevented the clipboard from opening. The run remains **PARTIAL**. Current-binary AI generation, full accessibility and high-DPI coverage, and complete locale and theme acceptance remain open.

## 2026-12-07 r35 status

No additional native UI walkthrough or screenshot was produced in r35. The r34 screenshots remain the latest live Windows WebView2 evidence. The r35 Python GUI runner passed 40 assertions across 24 modules, which does not extend native display-scale, accessibility, clipboard, or model-inference acceptance.
