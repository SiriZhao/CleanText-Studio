# CleanText Studio 3.0.0 (released)

The React workspace runs in the browser and in the Tauri desktop app. The desktop app uses separate native Python processes for document operations and intelligence. Editing, templates, static checks, version history, project assets and workflow exports are available offline.

## Build and install on Windows

From the repository root, prepare the locked Python and npm dependencies using the supported development environment. Install Rust and Inno Setup 6. The application uses the Windows WebView2 runtime.

From `web`, build the native sidecar with `python src-tauri/build_sidecar.py`, build the desktop executable with `npm run tauri:build -- --no-bundle`, and package it with `./scripts/build-installer.ps1`. The installer contains the executable, sidecar, templates, locales and notices. Model weights and llama.cpp are fetched through model management when needed. The installer uses the existing Windows application ID and places user assets in the application profile. Its isolated test mode assigns a distinct application ID and shortcut group.

Build the browser workspace with `npm run build`. Its deployable files are in `web/dist`. Run `python web/scripts/package_preview.py` from the repository root to produce a verified ZIP for a preview build. The archive is for browser deployment. The desktop release ships standard installers.

## Local intelligence

In **Settings & About → AI and models**, choose Qwen 3.5 2B or 4B, download and verify the pinned GGUF, then load the model. The first load may install the pinned llama.cpp runtime for your platform. Once the files are available, the runtime can load with AI network access turned off. Model selection affects AI Writing and Prompt Studio, while the target agent controls Prompt Studio export conventions.

**Model providers** supports OpenAI, DeepSeek, Anthropic, Gemini and OpenAI-compatible endpoints. Supply the endpoint, the model ID and your key, then save and test the connection. The operating system credential store holds keys when available. Cloud generation asks for confirmation before sending the input.

## Write and use prompts

In **AI Writing**, import or paste text, choose a tool and generate a separate result. Open Diff to review individual edits before applying them to the source. Open the result in Format Converter for document export.

In **Prompt Studio**, create a prompt or choose from 90 offline templates in nine categories. Attach a reference and highlight a passage to include only that range. A configured model can summarize the selected passage. The original stays in the asset so you can compare it and choose the summary explicitly.

Configure the target agent and the inference model independently. Preview the expanded instruction before copying, testing, or adapting it for another target. Use **Problems** for static checks and **Review with AI** for model findings. A suggested replacement can be applied where the quoted source appears exactly once. Compare and apply text and configuration changes from the **Diff** panel. Restore creates a new version and retains the older records.

The **Playground** accepts saved test inputs with variable bindings, a comparison version, an alternate temperature, and a second model. A test against two installed local models loads them in sequence and restores the original selection. The report records the response, assertions, elapsed time, actual input and available usage.

Use **Export center** to preview project instructions in multiple formats or build an Agent Skill. Assign included attachments to references, assets or scripts. The browser exports a ZIP. The desktop app can export a directory beneath a location you select. Workflow packages include node instructions, workspaces, handoffs and an execution order.

Asset packs use a versioned JSON or YAML schema. Imports remap conflicting asset identifiers and keep project, profile and policy references. Settings backups include draft and workspace data. Keep a backup before moving to another browser profile or device. Export attachments and prompts only after reviewing their contents.

## Extend the workspaces

- Writing operations are defined in [writing-tools.ts](../../web/src/product/writing-tools.ts). Add applicable parameter fields in [WritingWorkspace.tsx](../../web/src/product/WritingWorkspace.tsx).
- Scenario resources live in [prompt-templates.json](../../web/src/product/prompt-templates.json) and [localized template content](../../web/src/product/prompt-template-locales.json). Keep template IDs stable. Preserve escaped variable syntax and validate exports with the domain tests.
- Put target formats in [studio-export.ts](../../web/src/product/studio-export.ts) and assertion rules in [assertion-rules.ts](../../web/src/product/assertion-rules.ts). Keep generic formats available when a platform convention is uncertain.
- Put project, workflow, version and validation logic in [studio-domain.ts](../../web/src/product/studio-domain.ts). Add schema migration if the persisted shape changes.
- Share inference through [native-intelligence.ts](../../web/src/product/native-intelligence.ts) and the native service. Add provider capabilities to the existing registry and keep document processing independent of model lifecycle.
- Add visible interface strings to [translation catalogs](../../src/cleantext_studio/i18n/translations) and validate system locale selection, keyboard use and Arabic layout.
