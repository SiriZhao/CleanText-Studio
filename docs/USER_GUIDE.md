# 用户指南

## CleanText Studio 3.5.0 正式版

- [下载 v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [中文发行说明](../release-notes.md) · [English release notes](release/v3.5.0.en.md)
- 在文本清理中打开文件或载入示例。清理完成后可在源码和渲染预览之间切换，再复制或导出。
- 格式转换支持文件队列和目标格式预设。使用桌面版处理传统 DOC 文件及需要保留 Word 公式结构的文档。
- AI 写作可从清理页带入选段。拖动分隔线调整原文和结果宽度，或进入专注模式编辑单栏。用差异视图逐项取舍修改，再应用到原文。浏览器支持本地改稿，模型生成需在桌面端配置。
- 指令工坊可从任务描述、模板或空白指令开始。按需打开变量、预览和审查面板。用 Ctrl+S 或 ⌘S 保存快照，在历史记录中恢复旧版本。
- 在「设置和关于 → AI 与模型」管理本地模型。模型下载与运行时获取在桌面版进行，推理使用随附的 llama.cpp 运行时。
- 「设置和关于 → 存储与数据」支持导出备份和导入资产。AI 联网开关控制模型、运行时下载和云端生成。更新使用独立开关。

下面的经典桌面版说明适用于 v2.x。

## DOCX Structure-Aware Workflow

When you open a DOCX, the source panel shows an editable text projection of the
document. If you do not edit it, cleaning keeps the native document tree:
headings, lists, hyperlinks, table boundaries, merged cells, and supported
Word OMML remain structured through Preview and Word export.

If you edit the projection, the app invalidates the original tree and uses the
normal text recovery path for the edited content. This avoids reusing stale
structure after a manual change.

Preview shows real merged table spans. Word export writes native `gridSpan` and
vertical merge cells from the same model. Supported Word equations are imported
into the formula AST; unsupported equations remain visible and are reported as
fallbacks.

启动后在左侧粘贴文本或打开 TXT、MD、DOCX，在中间选择预设、换行等级和列表处理方式，再点击“开始清洗”。原文始终保留，右侧结果可编辑、撤销、恢复、复制及导出。修改原文后会提示结果过期，修改结果后会标记手动编辑。TXT 默认 UTF-8；Word 使用本地排版模板。应用不联网、不上传文本、不收集遥测。

“段落与换行”提供删除段落间换行、仅保留大分段之间的换行（默认）和保留所有段落间换行。“清理碎片化操作标签”在深度清洗中启用，只删除独立且高度确定的短标签。独立 URL 默认保留，也可选择合并到上一段或删除教程型链接。

AI 智能优化是可选步骤。先完成本地清洗，再在设置中配置自己的 Provider、Base URL、Model 和 API Key。点击 AI 智能优化后检查发送字符数、分块数、敏感信息和费用提示；AI 建议不会自动覆盖本地结果。无 API 配置或无网络时，本地清洗和导出不受影响。
