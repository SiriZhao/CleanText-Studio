# 用户指南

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
