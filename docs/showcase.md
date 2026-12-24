# 从混合笔记到可编辑的 Word 公式

打开 [field-notes.md](../evaluation/showcase/field-notes.md)。这份人工编写的合成样本刻意省略了表头分隔行。第一行数据同时含有分式、根式、下标和代码竖线，末尾还有一段包含美元符号的 Python 字符串。读者可以直接核对列数、单位、字母和标点。

## 在工作台复现

打开 [Web 工作台](https://sirizhao.github.io/CleanText-Studio/)或[桌面版](RELEASE.md)，导入样本。在清洗规则中保留 Markdown 标记并移除表情。执行清洗，检查 3 行 3 列、单元格里的两条公式、独立的求和公式及行内代码。导出 DOCX 后重新导入。将 `0.025 mg` 改为 `0.030 mg`，再次导出并核对该单元格。保留原文直接转换能保留更多样式和链接。

![Chromium 中的实际清洗与公式预览](../reports/showcase/web-field-notes.png)

浏览器实际下载的 [DOCX](../reports/showcase/web-field-notes.docx?raw=1) 与 [Markdown](../reports/showcase/web-field-notes.md) 可供复核。浏览器导出测试见 [Playwright](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/web/e2e/document-pipeline.spec.ts)。截图展示预览，原生对象由解包和 XML 断言验证。

![独立升级安装后的 Windows 工作台](../reports/showcase/desktop-field-notes.png)

桌面截图来自 Windows WebView2。打开示例时会启用保留 Markdown 的规则，再将左侧替换为同一份笔记。检查右侧两项列表的编号，确认字号、数学布局和表格分列。[安装记录](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/reports/engine/diagnostic-upgrade-result.json)可与[工作台运行记录](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/reports/engine/native-non-ai-acceptance.json)中的程序哈希交叉核对。

## 在终端复现

安装[对应系统的 wheel](AUTOMATION.md)后，在包含 `evaluation/showcase/field-notes.md` 的目录运行前两条命令，先创建空的 `build` 文件夹。第三条命令和后文的复核脚本仅适用于 [v3.5.0 历史源码](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0)。

```sh
cts inspect evaluation/showcase/field-notes.md
cts convert evaluation/showcase/field-notes.md -o build/notes.docx
python scripts/showcase_automation.py --output build/demo
```

[演示脚本](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/scripts/showcase_automation.py) 用同一输入依次跑 CLI、stdio MCP 工具发现和实际文件转换，拒绝越界路径，回读 DOCX，再独立检查 ZIP 和 XML。输出目录应为空。检查 `evidence.json` 和三份 Word 输出中的 `w:tbl`、9 个 `w:tc`、3 个 `m:oMath`。定位第一条数据的第二列，可见 `m:f/m:den/m:rad`。表格中 `a|b` 属于一个单元格，代码字符串里的 `$not_math$` 不能变成第 4 个公式。见[客户端配置](AUTOMATION.md)。

## 对比实际输出

| 入口 | 可打开的文件 | 应核对的差异 |
| --- | --- | --- |
| CLI 直接转换 | [direct.docx](../reports/showcase/automation/direct.docx?raw=1) | 保留原生链接。 |
| CLI 先清洗再转换 | [cleaned.txt](../reports/showcase/automation/cleaned.txt) → [cleaned.docx](../reports/showcase/automation/cleaned.docx?raw=1) | 默认纯文本策略保留链接文字，移除 URL 和 Markdown 标题标志。 |
| MCP | [agent.docx](../reports/showcase/automation/agent.docx?raw=1) | 与直接转换的表格、公式及链接语义一致。 |
| 桌面 sidecar | [desktop.docx](../reports/showcase/desktop/desktop.docx?raw=1) | 直接调用打包引擎的导出操作，跳过系统文件对话框。 |

[客户端结果](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/reports/showcase/automation/evidence.json)与[打包引擎结果](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/reports/showcase/desktop/desktop.json)记录了同一输入的哈希。Microsoft Word 16.0 已只读打开以上四份文件和浏览器下载的 DOCX。[Word 记录](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/reports/engine/word.json)逐份列出表格尺寸、公式总数、所在单元格和打开前后哈希。

在仓库根目录执行 `python scripts/check_engine_evidence.py` 可离线复核归档文件与结果之间的对应关系。Windows 装有 Word 和 Office 互操作程序集时，关闭 Word 后执行 `powershell.exe -NoProfile -NonInteractive -STA -File scripts/verify_showcase_word.ps1` 可重做实机回读。它会刷新 Word 记录。字体、分页和实际编辑另存仍需人工检查。

[工程案例与基准](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/docs/ENGINEERING_CASE.md) · [中英文现场讲解](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/docs/PROJECT_STORIES.md) · [候选版验收](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/reports/engine/DELIVERY.md)
