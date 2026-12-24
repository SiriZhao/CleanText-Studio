# Changelog

## 3.5.1 — Preview

- Word export will preserve readings such as `Δ=0.018 mg` within prose while keeping standalone equations editable.
- Windows, macOS and Linux will ship together after installation checks. The current stable download is [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0).

[English preview](docs/release/v3.5.1.en.md) · [中文预告](docs/release/v3.5.1.zh-CN.md)

## 3.5.0 - 2026-12-18

- Redesigned AI Writing around focused editing, adjustable panes and selective diff review.
- Simplified Prompt Studio with a task-first start screen, template previews and on-demand tools.
- Shipped the shared Rust/WebAssembly table parser, Word conversion improvements and local CLI and MCP tools.
- Refreshed the screenshots, localized download guides and [release notes](docs/release/v3.5.0.en.md).

## 3.1.0-rc.1 (local candidate)

Shared Rust/WASM table recovery, editable equation and merge fidelity fixes, and local CLI / MCP tools. [Build and compatibility notes](docs/release/v3.1.0-rc.1.en.md).

## 3.0.0 - 2026-12-10

Stable release. Native install, launch, upgrade, and uninstall acceptance passed for all three desktop installers on GitHub Actions' Windows, macOS 15, and Ubuntu 24.04 runners.

### Added

- Shared Cleanup, Document Conversion, AI Writing, Prompt Studio, and Settings & About workspaces.
- AI Writing adopts the same lightweight width separator as the other workspaces, preserving full drag behavior and editor state.
- Browser screenshots of the light Cleanup workspace and dark AI Writing workspace under `assets/screenshots/v3.0.0/`.

### Distribution

- Standard desktop installers only: Windows x64 Inno Setup EXE, macOS arm64 DMG, and Linux x86_64 DEB for Ubuntu 24.04.
- The online Web workspace continues, with a separate offline Web ZIP archive.
- Portable ZIP, macOS ZIP, and Linux tar.gz packages are no longer shipped for v3; earlier builds remain in the release history.

### Verification status

- Windows acceptance covers fresh install, custom and spaced paths, explicit recovery from a protected prior install, upgrade from a SHA-256-verified v2.5.5-r1 payload, launch and smoke, uninstall, reinstall, and Prompt Studio IndexedDB persistence.
- macOS and Linux acceptance cover package structure, installed sidecar architecture, cleanup smoke, launch, data retention, and removal.
- Windows packages are unsigned; the macOS package is unsigned and not notarized. Model downloads and real cloud inference depend on the user's own provider and key and are outside automated CI acceptance.

## 2.5.5, revision 1

- Embed format conversion, AI refinement, and settings in the desktop workbench without discarding document state.
- Remove the redundant brand header and default the interface language and theme to system preferences on both platforms.
- Use the desktop terminology catalog in the Web app and support all 12 desktop interface languages, including Arabic RTL.
- Export browser cleanup results as UTF-8 TXT, structured Markdown, or DOCX. Clarify browser limitations and link to desktop downloads in About & help.

## 2.5.5 - 2026-11-29

- Rebuild the desktop and Web workspaces with a shared visual system, compact actions, collapsible navigation, and separate Source and Result cards.
- Add a grouped Rules inspector, Preview and Text views, a single-pane layout for narrow screens, and a redesigned conversion dialog and About & help.
- Persist System, Light, and Dark appearance preferences and navigation state. Improve keyboard navigation and right-to-left layout.
- Retain local Markdown, TXT, and DOCX workflows. Legacy binary DOC conversion remains desktop-only and requires LibreOffice.

## 2.5.0 - 2026-11-28

### Added

- Unified deterministic document conversion APIs for Markdown, TXT, DOCX, and real binary DOC input through a local LibreOffice bridge when installed.
- Agent-ready Markdown presets and a browser-local Web workspace in `web/` for Markdown, TXT, and DOCX workflows.
- Markdown rendering, download, copy, theme, language, and local-only privacy controls in the Web workspace.

### Fixed

- HTML table regions are restored from their detected source spans, preserving tables embedded after headings and prose without duplication or loss.
- Ordered list markers are removed from semantic list item content before preview and Word renderers add numbering.

### Compatibility

- Complex merged tables exported to Markdown use standards-compliant HTML table fallback with a diagnostic warning.
- Real `.doc` input is available when LibreOffice is installed locally. The Web workspace labels `.doc` as desktop-only.

## 2.1.0 - 2026-08-11

### Added

- Add native DOCX source import through `DocxSourceAdapter -> DocumentTree`
  and a structure-aware `SmartDocumentEngine.process_tree()` path that avoids
  flattening unedited DOCX back to text.
- Add `SourceDocument`, source tree validity state, source revision metadata,
  and explicit invalidation when the DOCX text projection is edited.
- Add canonical merged-cell support: row/column, row span, column span, merge
  anchor, continuation cell, merge origin, and header role.
- Read DOCX `w:gridSpan` and `w:vMerge` directly from OOXML; read HTML
  `rowspan` and `colspan` into the same model.
- Render merged tables with real spans in Preview and restore horizontal and
  vertical merges in Word export.
- Add Word OMML import into the shared Formula AST with safe whole-formula
  fallback for unsupported structures.
- Add package coverage gates, deterministic fuzz coverage, a bounded
  performance regression, dependency lock, dependency audit, user-visible
  string audit, and CycloneDX SBOM generation.
- Stop tracking historical release binaries and publish release artifacts only
  through GitHub Releases.
- Add macOS Apple Silicon support, Linux x86_64 support, platform-aware paths
  and resources, platform-aware shortcuts, and real Windows/macOS/Linux CI
  package builds.

### Fixed

- Remove hardcoded user-visible Qt strings from open/import/exit/AI/residual
  dialogs and route them through all 12 translation catalogs.
- Preserve HTML table structure when copied HTML tables are mixed with
  surrounding prose.
- Keep table formulas and native OMML in document order through DOCX import,
  structure-aware cleaning, Preview, and DOCX export.

### Compatibility

- The v1.4.2 ordinary-cleaning freeze remains unchanged.
- FormulaShield, Formula AST, OMML export, DocumentTree, Preview, DOCX/TXT
  export, AI BYOK, themes, and the 12-language UI remain supported.
- Plain Text and Markdown continue to use the existing text cleaning and
  structure recovery path.
- Windows behavior is unchanged; macOS and Linux desktop packages are added
  without a version bump.

## 2.0.1 - 2026-08-08

### Fixed

- Fix Windows light-theme dialogs receiving transparent or black top-level
  client backgrounds while retaining dark text.
- Parse mathematical limits and n-ary operators as complete semantic AST
  nodes, including their lower limit, upper limit, and operand.
- Export `\lim` through native Office Math limit structures instead of a
  generic subscript, and keep summation, product, and integral operands inside
  the owning `m:nary/m:e` element.
- Preserve n-ary and limit bounds through Preview and Unicode fallback output.
- Keep preview scroll content and table viewports on the current theme surface
  after a live light/dark/system-theme switch.

### Improved

- Replace leaf-presence formula checks with AST-aware OMML validation for
  fractions, roots, scripts, n-ary operators, limits, matrices, cases, token
  order, and token multiplicity.
- Add real Qt render regression tests for Main, About, Help, AI configuration,
  message boxes, existing dialogs, Preview, and System theme changes.
- Add namespace-aware DOCX XML assertions and a complex mathematical semantics
  fixture covering inline, display, list, paragraph, and table-cell formulas.
- Reuse the authoritative math AST already stored in DocumentTree during DOCX
  export instead of reparsing formula source.

### Compatibility

- The ordinary text-cleaning freeze remains unchanged. FormulaShield,
  DocumentTree, Markdown tables, multilingual cleaning, AI configuration,
  Preview, DOCX/TXT export, and the GUI remain supported.

## 2.0.0 - 2026-08-08

### Added

- Add script-aware line joining and sentence-boundary handling for Latin,
  Cyrillic, Arabic, Devanagari, CJK, and Hangul text.
- Add confidence-based heading and table detection, including Markdown, tab,
  and aligned-text table sources.
- Add a native-order DOCX source adapter that preserves interleaved
  paragraphs, tables, links, lists, formatting, and document direction.
- Add multilingual regression fixtures and Unicode/protected-span invariants
  across all twelve supported interface languages.

### Improved

- Normalize Unicode conservatively without changing protected code, formulas,
  URLs, or meaningful script-specific characters.
- Use one validated document tree for Preview and DOCX export, including native
  Word tables, editable OMML equations, hyperlinks, and RTL paragraphs.
- Replace user-visible cleaner audit strings with locale-neutral machine IDs
  and make optional AI prompts preserve the source language and untrusted-data
  boundary.
- Rebuild all twelve localized project homepages and capture the v2.0.0
  showcase from the real Qt application and Microsoft Word.

### Fixed

- Avoid merging structural boundaries or complete sentences in multilingual
  documents.
- Preserve formula delimiters and protected spans during residual detection.
- Prevent low-confidence prose from being promoted to headings or tables.
- Keep DOCX blocks in their original document order instead of appending all
  tables after all paragraphs.

### Compatibility

- FormulaShield, the Math AST and OMML renderer, Markdown table parsing,
  DocumentTree, Preview, the DOCX renderer, and the GUI remain supported.
- Basic cleaning remains local-first; optional AI optimization still requires a
  provider configured explicitly by the user.

## 1.6.0 - 2026-07-22

### Added

- Introduce a unified Document AST with source metadata, safe fallback nodes,
  structured tables, mathematical runs, lists, quotations, code blocks, and
  headings.
- Add the Smart Document Structure Recovery Engine, source adapters, a
  structural validator, and an AST-driven preview/DOCX parity path.
- Add a complex multilingual document fixture, DOCX legacy-output fixture,
  benchmark scripts, and structural, table, formula, and parity reports.

### Improved

- Preserve formula and table nodes through cleaning, preview, and export
  rather than re-detecting them independently in each output path.
- Scan complex inline and block formulas before Markdown, line-break, list,
  table-cell, and decorative-symbol cleanup so mathematical variables keep
  their original paragraph or cell position.
- Render the same validated DocumentTree in Preview and DOCX output, including
  table-cell formulas and source-to-output node identifiers.
- Rebuild all twelve localized project homepages and regenerate the v1.6.0
  Qt/Word showcase from current source.
- Coalesce adjacent list items in the document model so Word native numbering
  has a single authoritative marker.
- Extend native formula support to `\\partial`, `\\overline`, and
  `\\underline`, including native Office Math underline output.
- Strengthen formula/table parity, README, screenshot, translation, packaging,
  and release quality gates.

### Fixed

- Prevent supported inline formula variables from disappearing when prose is
  normalized.
- Preserve table row, column, cell, and formula ownership through Preview and
  native Word-table export.
- Remove formula-failure markers and supported raw LaTeX residue from the
  verified complex-document export path.
- Keep the localized untitled-document label synchronized when the interface
  language changes, while preserving the `CleanText Studio` brand name.

### Compatibility

- The v1.4.2 ordinary-cleaning freeze remains unchanged.  Unsupported or
  malformed formulae are retained with warnings instead of being discarded.

## 1.5.3 - 2026-07-22

### Added

- Add a compatibility `DocumentAst` view that separates paragraphs, headings,
  tables, display math, code, lists, and quotes for structured rendering.
- Add `FormulaShield` and `FormulaValidator` so formula candidates are
  protected before ordinary cleanup and malformed expressions are retained with
  an explicit parse-failure marker.
- Preserve structured table-cell runs, explicit cell line breaks, and inline
  mathematical expressions through DOCX rendering.
- Add a formula/table benchmark, 104 formula-context regression cases, DOCX
  XML auditing, and repeatable verification scripts.

### Fixed

- Prevent Unicode symbols inside a Markdown-table row from incorrectly turning
  the whole row into a standalone math block.
- Preserve multi-line `aligned`, `align`, and `gather` display environments as
  native structural OMML rather than literal TeX row separators.
- Write table formulas as native editable Office Math instead of flattening
  supported LaTeX into ordinary Word text.

### Compatibility

- Ordinary text cleaning, links, lists, and the v1.4.2 cleaning freeze remain
  unchanged; this release only expands structured math and table handling.

## 1.5.2 - 2026-07-17

### Fixed

- Detect un-delimited mathematical expressions following Chinese or English
  prose, including list items and table cells.
- Convert complete complex formula runs instead of leaving supported LaTeX
  commands as ordinary Word text.
- Keep `\mathbf`, `\mathcal`, `\text`, `\hat`, roots, delimiters, n-ary
  operators, Greek symbols, and related scripts in editable OMML.
- Remove duplicate Markdown markers when Word applies native ordered-list
  numbering.

### Improved

- Share the formula AST between preview and DOCX rendering.
- Add a complex-formula index, DOCX XML audit, and verification report with
  native/fallback counts.

### Compatibility

- Non-math cleaning output remains frozen against the v1.4.2 baseline.

## 1.5.1 - 2026-07-17

### Fixed

- Keep CleanText Studio, SiriZhao, MIT License, the version, copyright subject,
  and the GitHub URL immutable in every localized About dialog.
- Show the repository MIT LICENSE text directly instead of a translated legal summary.

### Compatibility

- Cleaning, table, formula, DOCX, and TXT output behavior remains unchanged.

## 1.5.0 - 2026-07-17

### Added

- Centralized `I18nService`, stable translated enum models, and a local Help dialog.
- Shared rounded card and theme-token primitives for the three primary panels.
- Strict catalog auditing that rejects incomplete locale resources instead of mixing per-key English fallbacks.

### Fixed

- Refresh presentation labels from stable values rather than translated combo-box text.
- Replace the former one-message Help popup with a scrollable, re-translatable dialog.
- Remove square panel-title and rule-summary surfaces from the primary theme path.

### Compatibility

- Cleaning, table, mathematical-formula, DOCX, and TXT output behavior remains frozen against the v1.4.2 fixture.

## 1.4.2 - 2026-07-17

### Fixed

- Refresh result-mode choices, result actions, rule-count feedback, math tooltips, and the status bar when the interface language changes.
- Keep translated combo-box labels separate from their stable cleaning-option values.
- Correct the legal font fallback order: no Apple or unverified HarmonyOS font is bundled or assumed available.
- Harmonize panel-title, rule-summary, combo-box, checkbox, focus, and button rounding through shared design tokens.

### Changed

- Rebuild the English and Chinese project landing documentation for v1.4.2 and add README validation tooling.
- Localization, fonts, style, documentation, and packaging only: cleaning and document-export results remain frozen.

## 1.4.1 - 2026-07-17

### Fixed

- Complete runtime refresh of the three-panel shell, cleaning controls, placeholders, metadata, and stable combo-box selections.
- Fix Simplified Chinese settings labels and option descriptions falling back to English.
- Add deterministic locale aliases for regional Chinese, English, and Portuguese system locales.
- Keep selected checkbox indicators high-contrast in both themes.

### Changed

- Localization remains presentation-only; the v1.3.2 cleaning-output freeze baseline is unchanged.

## 1.4.0 - 2026-07-17

### Added

- Offline runtime localization infrastructure with Simplified/Traditional Chinese, English, Japanese, Korean, Spanish, French, German, Brazilian Portuguese, Russian, Arabic, and Hindi catalogs.
- System locale detection, live language selection, Arabic RTL layout switching, locale-aware font fallback, and translation catalog validation.
- Stable `QComboBox` data values so translated labels never affect cleaning options.
- High-contrast SVG checkmarks for selected setting checkboxes.
- Cleaning-output SHA256 freeze verification and translation contribution documentation.

### Changed

- Localization and UI presentation only: CleaningPipeline behavior and defaults remain frozen from v1.3.2.

## 1.3.2 - 2026-07-13

### Fixed

- Render inline LaTeX variables in Chinese paragraphs as native Word OMML.
- Prevent supported `\lambda`, `\xi`, delimiters, and other formula source from reaching normal Word text.
- Preserve the ordering and punctuation of mixed text and inline formulas.
- Prevent contextual short titles from being formatted as list content.
- Remove Markdown emphasis residue, empty decorative Emoji columns, and soft-line fragments in tables.
- Export table-cell formulas as native OMML instead of plaintext.

### Improved

- Add structured paragraph inline runs shared by preview and Word export.
- Add content-aware table width planning and empty-column statistics.
- Add DOCX XML regression checks for inline formulas, tables, and source residue.

## 1.3.1 - 2026-07-13

### Added

- Safe Formula AST with offline rich-text preview rendering and integrity validation.
- Native OMML conversion for common fractions, roots, scripts, n-ary operators, Greek letters, matrices, cases, functions, and Chinese `text` nodes.
- Deep Markdown and HTML cleanup for table cells while preserving inline formulas.

### Fixed

- Formula preview no longer exposes supported LaTeX commands or outer delimiters.
- Word export no longer writes supported formulas as ordinary LaTeX text.
- Formula fallback removes outer delimiters and preserves complete readable content.
- Table headers and cells no longer retain Markdown emphasis or separator rows.

### Changed

- Preview and DOCX export now consume the same parsed formula expression stored on `MathBlockData`.
- README sections are reordered around downloads, current release features, and real screenshots.

## 1.3.0 - 2026-07-13

### Added

- LaTeX inline, display, and common environment recognition and protection.
- Unicode math, plain-equation confidence detection, equation numbers, warnings, and statistics.
- Editable native Word OMML export for fractions, roots, scripts, Greek symbols, and simple matrices.
- Offline lightweight math preview and table-cell formula export.

### Fixed

- Prevent Markdown cleanup from damaging formula asterisks, underscores, and LaTeX commands.
- Preserve display-math boundaries across paragraph layout modes.
- Avoid treating dollar prices as unclosed math.
- Fall back to original LaTeX when conversion is unsupported instead of failing DOCX export.

### Changed

- Math regions are protected before Markdown, whitespace, and paragraph processing.
- Document blocks now carry a unified MathBlockData payload.

## 1.2.2 - 2026-07-13

### Added

- 深度 Markdown 结构解析、教程式操作标签清理和三种上下文感知独立 URL 策略。
- 块感知清洗残留检测、实际修改记录、表格畸形行提示和 Word 导出前结构摘要。
- 标题、列表、表格、引用和代码共用的统一文档块元数据。

### Fixed

- 修复 `#1`、C# 和正文话题井号被误判或误合并。
- 修复独立分隔线、粗体、链接、脚注定义和复杂标题偶发残留。
- 修复代码块残留误报、有序列表被当作标题以及表格导出数据源不同步。
- 修复默认清洗错误删除教程 URL；独立 URL 现在默认保留。

### Changed

- 重构本地清洗 Pipeline、段落布局、统计和残留警告模型。
- 结果预览、清洗文本与 Word 导出共享同一组结构化文档块。

## 1.2.1 - 2026-07-12

### Fixed

- 修复 Markdown 标题、分隔线、强调标记和列表符号残留。
- 修复 AI 模板标签、文档边界聊天语句和教程型 URL 残留，同时保护正文内容与普通网址。
- 修复代码块在段落格式化阶段可能被插入额外空行。

### Changed

- 将清洗流程拆分为 Normalize、Markdown Parser、Structure Cleaner、AI Pattern Cleaner、URL Cleaner 和 Paragraph Formatter 阶段。
- 统一标题、普通段落、连续列表、代码及表格的空行输出，并增加 Markdown、AI 模板和空行清理统计。

## 1.2.0 - 2026-07-12

### Added

- Markdown 表格增强解析、结构化预览和真实 Word 表格导出。
- Word 导出效果提示、结构检测和导出完成文件夹入口。

### Fixed

- 修复 Word 导出表格内容丢失和复杂 Markdown 表格解析失败。

### Improved

- AI 配置模型刷新与接口状态、控件箭头、顶栏尺寸、Tooltip 和导出流程。

### Removed

- 删除不稳定的聊天套话清理功能及其规则、统计和测试。

## 1.1.1 - 2026-07-12

### Added

- 系统主题自动跟随及浅色、深色固定模式。
- 三种明确的段落换行模式。
- Provider 默认 Base URL、推荐模型和恢复默认功能。
- 开发者、版权、隐私和项目主页信息完整的关于页面。
- 新版浅色、深色、Provider、段落模式、结果和关于截图。

### Fixed

- 修复 DeepSeek 错误显示 OpenAI Base URL、提供商切换不更新模型建议。
- 修复离线聊天式套话清理对 Emoji、Markdown、前导空行和组合句无效。
- 修复段落模式语义不明确、下拉框箭头区域圆角和弹窗主题不一致。

### Changed

- 重构 ProviderPreset、ParagraphLayoutEngine、主题 watcher、字体回退和 DesignToken。
- 改进 API 配置窗口、控件状态、间距、圆角和主界面视觉层级。

## 1.1.0 - 2026-07-12

### Added

- 用户自带 API 的可选智能优化，支持 OpenAI、DeepSeek、Anthropic、OpenAI 兼容和本地兼容接口。
- Windows Credential Manager 密钥存储、结构化输出与 Schema 校验。
- 结构感知分块、请求规模估算、敏感信息发送前提醒、取消和统一错误模型。
- AI 发送前确认及本地结果/AI 建议差异确认。

### Changed

- 配置增加 Provider 元数据，配置文件和导出内容不包含 API Key。
- 主界面结果区增加独立 AI 智能优化步骤；本地清洗仍可完全离线使用。

### Security

- API Key 不以明文写入普通配置或日志。
- 模型输出必须通过 JSON 与 Pydantic Schema 校验，文档内指令仅视为数据。

## 1.0.1 - 2026-07-12

### Fixed

- 修复四级至六级、无空格、Tab、全角空格和全角井号 Markdown 标题残留。
- 修复标题与粗体标记嵌套、独立分隔线、列表符号和正文连接号混淆。
- 修复完整步骤句可能被错误合并及重复清洗继续改变文本。

### Changed

- 主界面重构为输入、清洗设置和结果三个区域，操作按钮归属对应面板。
- 改进浅色/深色主题、高 DPI 布局、列表处理方式、统计和错误状态。

### Added

- 清洗预设、三种列表处理模式、残留检测、结果过期及手动编辑状态。
- 会话状态模型和可折叠设置栏。

## 1.0.0 - 2026-07-11

- Initial local-first text cleaning, TXT/DOCX import and export, Windows GUI and packaging workflows.
