# 表格与公式核对 · Check tables and equations

[完整示例](../showcase.md) · [转换范围](../DOCUMENT_CONVERSION.md) · [排查问题](../TROUBLESHOOTING.md)

## 先试一张三列表格

打开[示例笔记](../../evaluation/showcase/field-notes.md?plain=1)。里面的表格省略了常见的表头分隔行。保留 Markdown 格式并查看预览，再导出为新的 Word 文件。

1. **列数。** 表头和两行数据应形成三行三列。检查包含 `a|b` 的单元格，代码中的竖线应留在同一格。
2. **公式。** 检查表内的分式、根式与上下标，再检查表格下方的求和式。包含美元符号的代码字符串应保留为文字。
3. **回读。** 在副本中修改一个数值，保存后重新打开，核对数字、单位和表格行数。原件保留供对照。

## Which output should I compare?

| File | What to check |
| --- | --- |
| [Direct conversion](../../reports/showcase/automation/direct.docx?raw=1) | The table has three rows including the header. Its three columns stay aligned. |
| [Browser output](../../reports/showcase/web-field-notes.docx?raw=1) | Check the supported equations and compare them with the [browser preview](../../reports/showcase/web-field-notes.png). |
| [Cleaned text](../../reports/showcase/automation/cleaned.txt) | Look for retained words and the absence of formatting you chose to remove. |
| [MCP output](../../reports/showcase/automation/agent.docx?raw=1) | Compare the table, equations and links with the direct conversion. |

If a row is split, check for unmatched backticks and compare the column count across rows. For an ambiguous table, add an explicit Markdown header separator in a copy and try again. Keep the original document until the comparison is complete.
