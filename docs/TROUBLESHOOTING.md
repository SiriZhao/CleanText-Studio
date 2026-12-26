# 故障排查 · Troubleshooting

[下载安装](RELEASE.md) · [Windows](WINDOWS.md) · [Web](../web/README.md) · [CLI 与 MCP](AUTOMATION.md)

## 文档导出有差异

先用[示例笔记](../evaluation/showcase/field-notes.md?plain=1)复现。对照[参考文件](../reports/showcase/automation/direct.docx?raw=1)，再复制自己的文档，只保留出现问题的段落。请用编造的数据替换姓名、编号和原始读数。

| 现象 | 检查方法 |
| --- | --- |
| 表格多出一列 | 检查单元格中的反引号和竖线是否与[表格示例](examples/tables.md)一致。 |
| 链接只有文字 | 比较直接转换与先导出纯文本的结果。需要保留链接时从原稿直接转换。 |
| 公式只能选中文字 | 确认输出为 DOCX。在 Word 中尝试编辑示例分式，再核对[支持范围](DOCUMENT_CONVERSION.md)。 |
| 旧版 DOC 无法打开 | 在桌面端检查是否安装了 LibreOffice，或先用可信的本地软件另存为 DOCX。 |
| 网页刷新后找不到内容 | 核对当前浏览器配置和站点地址，检查下载目录。切换浏览器或清除站点数据前先导出。 |
| 批量任务中某一份失败 | 先看对应文件的结果，检查文件大小、格式和同名输出，再为失败项指定新文件名。 |

## Before reporting a problem

Try the [sample note](showcase.md) with the same format and settings. If it works, reduce a copy of your file to one paragraph or one table that reproduces the issue. Use invented values in that copy. For a download problem, compare the checksum with the matching release before opening the file.

Include the app version, operating system, interface language, input format, steps and expected result in a [bug report](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml). Omit private files, client credentials and identifiers. Use the [security reporting channel](../SECURITY.md) for sensitive findings.
