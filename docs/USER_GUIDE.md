# 用户指南

[所有指南](README.md) · [桌面版下载与校验](RELEASE.md) · [Web 版使用方法](../web/README.md) · [v3.5.1 预告](release/v3.5.1.zh-CN.md)

## CleanText Studio 3.5.0 正式版

- [下载 v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [中文发行说明](../release-notes.md) · [English release notes](release/v3.5.0.en.md)
- 在文本清理中打开文件或载入示例。清理完成后可在 Markdown 原文和渲染预览之间切换，再复制或导出。
- 网页版和桌面版的转换队列都能容纳 100 个文件，单个文件上限为 20 MiB。两端都能导出可编辑的 Word 公式，网页版支持部分 OMML。处理传统 DOC 文件需要桌面版和本机安装的 LibreOffice。
- AI 写作可从清理页带入选段。拖动分隔线调整原文和结果宽度，或进入专注模式编辑单栏。用差异视图逐项取舍修改，再应用到原文。浏览器支持本地改稿，模型生成需在桌面端配置。
- 指令工坊可从任务描述、模板或空白指令开始。按需打开变量、预览和审查面板。用 Ctrl+S 或 ⌘S 保存快照，在历史记录中恢复旧版本。
- 在桌面版的「设置和关于 → AI 与模型」中分别下载本地模型和 llama.cpp 运行时。下载完成后可离线推理。
- 「设置和关于 → 存储与数据」支持导出备份和导入资产。AI 联网开关控制模型、运行时下载和云端生成。更新使用独立开关。

## 安装与更新

安装前请在[下载与校验](RELEASE.md)中匹配系统与架构，并核对同一版本的 SHA-256。更新前先备份文档、设置和模板。

Before installing, [match the download to your system](RELEASE.md) and compare the SHA-256 with the value for that exact file. Back up documents, settings and templates before upgrading.

## 试一次带公式的文档转换

1. 打开[在线工作台](https://sirizhao.github.io/CleanText-Studio/)，将[示例笔记](../evaluation/showcase/field-notes.md?plain=1)的原文复制到「格式转换」，选择从 Markdown 转为 DOCX。
2. 查看转换结果。示例的表头下方少了一行分隔符，转换后应得到 3 行 3 列，代码 `a|b` 位于同一个单元格中。
3. 导出并用 Word 打开。对照[示例 DOCX](../reports/showcase/web-field-notes.docx?raw=1)，检查表格中的两条公式和下方的求和公式。使用命令行或本地 MCP 的步骤见[自动化指南](AUTOMATION.md)。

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

## 经典桌面版（v2.x）

启动后在左侧粘贴文本或打开 TXT、MD、DOCX，在中间选择预设、换行等级和列表处理方式，再点击“开始清洗”。原文始终保留，右侧结果可编辑、撤销、恢复、复制及导出。修改原文后会提示结果过期，修改结果后会标记手动编辑。TXT 默认 UTF-8；Word 使用本地排版模板。基础清洗在本机完成。联网选项见[隐私说明](PRIVACY.md)。

“段落与换行”提供删除段落间换行、仅保留大分段之间的换行（默认）和保留所有段落间换行。“清理碎片化操作标签”在深度清洗中启用，只删除独立且高度确定的短标签。独立 URL 默认保留，也可选择合并到上一段或删除教程型链接。

AI 智能优化是可选步骤。先完成本地清洗，再在设置中配置自己的 Provider、Base URL、Model 和 API Key。点击 AI 智能优化后检查发送字符数、分块数、敏感信息和费用提示；AI 建议不会自动覆盖本地结果。无 API 配置或无网络时，本地清洗和导出不受影响。
