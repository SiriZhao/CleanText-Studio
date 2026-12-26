# 从混合笔记到可编辑的 Word 公式

打开 [field-notes.md](../evaluation/showcase/field-notes.md)。这份人工编写的合成样本刻意省略了表头分隔行。第一行数据同时含有分式、根式、下标和代码竖线，末尾还有一段包含美元符号的 Python 字符串。读者可以直接核对列数、单位、字母和标点。

## 在工作台复现

打开 [Web 工作台](https://sirizhao.github.io/CleanText-Studio/)或[桌面版](RELEASE.md)，导入样本。在清洗规则中保留 Markdown 标记并移除表情。执行清洗，检查 3 行 3 列、单元格里的两条公式、独立的求和公式及行内代码。导出 DOCX 后重新导入。将 `0.025 mg` 改为 `0.030 mg`，再次导出并核对该单元格。保留原文直接转换能保留更多样式和链接。

![Chromium 中的实际清洗与公式预览](../reports/showcase/web-field-notes.png)

[浏览器导出的 DOCX](../reports/showcase/web-field-notes.docx?raw=1) · [Markdown](../reports/showcase/web-field-notes.md?plain=1) · [桌面预览](../reports/showcase/desktop-field-notes.png)

## 从命令行比较两种导出

按[自动化指南](AUTOMATION.md)安装命令行工具。把示例笔记另存为 `field-notes.md`，在空的工作目录里执行以下命令。

```sh
cts convert field-notes.md -o direct.docx
cts inspect direct.docx
cts clean field-notes.md -o notes.txt
cts convert notes.txt -o cleaned.docx
cts inspect cleaned.docx
```

并排打开两份结果。对照原稿检查分式、上下标和单元格中的竖线。需要保留文档结构时，先直接转换。若只需摘录文字，再使用纯文本副本。

## 对比实际输出

| 入口 | 可打开的文件 | 应核对的差异 |
| --- | --- | --- |
| CLI 直接转换 | [direct.docx](../reports/showcase/automation/direct.docx?raw=1) | 保留原生链接。 |
| CLI 先清洗再转换 | [cleaned.txt](../reports/showcase/automation/cleaned.txt) → [cleaned.docx](../reports/showcase/automation/cleaned.docx?raw=1) | 默认纯文本策略保留链接文字，移除 URL 和 Markdown 标题标志。 |
| MCP | [agent.docx](../reports/showcase/automation/agent.docx?raw=1) | 与直接转换的表格、公式及链接语义一致。 |
| 桌面 sidecar | [desktop.docx](../reports/showcase/desktop/desktop.docx?raw=1) | 直接调用打包引擎的导出操作，跳过系统文件对话框。 |

## 在 Word 中复查

打开副本，检查表内分式能否编辑、求和式是否独立成行。修改一个数值，另存为新文件，再次打开核对。字体和分页可能因设备而异。对照[表格与公式示例](examples/tables.md)和[格式支持范围](DOCUMENT_CONVERSION.md)可以区分输入歧义与导出限制。

遇到差异时，参考[排查步骤](TROUBLESHOOTING.md)并保留一份只含虚构数据的样本。
