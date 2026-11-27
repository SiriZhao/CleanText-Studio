# 架构

## v2.1.0 Architecture Update

CleanText Studio v2.1.0 keeps the mature text pipeline intact and adds a
parallel native-DOCX path.

`DocxSourceAdapter.read_tree()` is the authoritative DOCX entry point. It
returns a canonical `DocumentTree` with body order, lists, hyperlinks, tables,
merged cells, formulas, and source metadata. `SourceDocument` carries the tree,
text projection, format, path, encoding, warnings, and metadata.

`SmartDocumentEngine.process()` dispatches on source type:

- `str` -> existing `clean_text()`
- `SourceDocument` without a tree -> existing text path
- `DocumentTree` / `SourceDocument.tree` -> `process_tree()`

`process_tree()` invokes `clean_tree()` in `document/structure_cleaner.py`.
The tree is deep-copied and cleaned in place, then projected to text for the
editor. It is never flattened and re-parsed when the DOCX source tree is valid.

`TableCellNode` and `TableCellData` now include row/column coordinates, row
span, column span, merge anchor state, continuation state, merge origin, and
header role. DOCX `w:gridSpan`/`w:vMerge` and HTML `rowspan`/`colspan` map into
this one model. Preview uses `QTableWidget.setSpan()`; DOCX export writes
`w:gridSpan` and `w:vMerge`.

`OMMLImporter` in `math/omml_importer.py` converts supported OMML to the same
`FormulaNode` AST used by Preview and OMML export. Unsupported OMML is retained
as a visible whole-formula fallback with a warning.

`DocumentSession` stores `source_tree`, `source_tree_valid`, `source_revision`,
`source_format`, and `source_encoding`. Editing the projection invalidates the
tree; a later clean uses the edited text recovery path.

管线依次执行 Unicode/HTML 修复、换行规范化、代码和表格保护、标题/列表/引用识别、Markdown/Emoji/分隔线清洗、操作标签与 URL 上下文处理、块级段落布局、残留检测和统计。`DocumentBlock`（兼容名 `TextBlock`）保存稳定 ID、类型、源范围、标题/列表层级、表格数据、保护状态、修改原因和警告；`DocumentSession` 区分原文、本地结果、编辑结果和导出状态。GUI 仅调度 `QThread`，结果经 Signal 返回，工作线程不访问 UI。文件导入、清洗、模板验证和原子 DOCX 导出保持分层。

可选 AI 层位于 `llm/`：UI 只依赖 `LLMProvider`，Provider 负责 SDK 映射和统一异常；Prompt 使用资源文件，输出经 JSON/Pydantic 校验。发送前执行规模估算和敏感信息扫描，密钥由 CredentialStore 交给系统凭据库。AI Worker 与本地 Worker 分离，AI 建议必须经差异确认才写入编辑结果。

`ProviderPreset` 统一 Provider 默认地址和模型建议；`ParagraphLayoutEngine` 根据结构块连接正文；`SystemThemeWatcher` 低频读取可替换的系统主题 reader；`FontManager` 只选择系统已安装字体；所有控件颜色、圆角和间距由 DesignToken 集中生成。表格解析器将连续 Markdown 表格行聚合为 `TableBlockData`，预览和 `DocxRenderer` 直接消费同一组块，不再独立解析原文。
