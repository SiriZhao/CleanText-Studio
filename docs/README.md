# 使用指南与示例 · Guides and examples

[简体中文](../README.zh-CN.md) · [English](../README.md) · [全部 12 种语言 / All languages](README_TRANSLATION_STATUS.md) · [界面图集 / Gallery](../assets/README.md)

**[打开 Web 工作台 / Open Web](https://sirizhao.github.io/CleanText-Studio/)** · [下载正式版 / Stable v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [v3.5.1 预告](release/v3.5.1.zh-CN.md) · [Preview in English](release/v3.5.1.en.md)

## 试一次文档转换 · Try an export

1. 打开[示例笔记](../evaluation/showcase/field-notes.md?plain=1)，复制原文到工作台。Open the sample and paste its Markdown into the workspace.
2. 保留 Markdown 标记并检查预览。Keep the Markdown formatting and look for a three-column table. The vertical bar inside `a|b` should stay in a single cell.
3. 导出 DOCX，打开其中的分式并试着修改分母。Export a DOCX file and edit the fraction in Word. Compare it with the [Web](../reports/showcase/web-field-notes.docx?raw=1), [desktop](../reports/showcase/desktop/desktop.docx?raw=1), [CLI](../reports/showcase/automation/direct.docx?raw=1) or [MCP](../reports/showcase/automation/agent.docx?raw=1) example.

[完整演示 / Walkthrough](showcase.md) · [浏览器预览 / Browser preview](../reports/showcase/web-field-notes.png) · [桌面预览 / Desktop preview](../reports/showcase/desktop-field-notes.png)

## 按任务查找 · Find a guide

| 任务 / Task | 文档 / Guides |
| --- | --- |
| 开始使用 · Get started | [用户手册](USER_GUIDE.md) · [Web & offline ZIP](../web/README.md) · [下载与校验 / Verify downloads](RELEASE.md) |
| 清理与转换 · Clean and convert | [Document formats](DOCUMENT_CONVERSION.md) · [Word 表格与公式](showcase.md) |
| 自动化 · Automate | [CLI & local MCP](AUTOMATION.md) · [转换后的文本 / Cleaned text](../reports/showcase/automation/cleaned.txt) |
| 可选 AI · Optional AI | [模型与 API 设置](API_CONFIGURATION.md) · [AI 数据流](AI_PRIVACY.md) · [隐私 / Privacy](PRIVACY.md) |
| 版本与许可 · Releases | [发行记录 / Releases](../release-notes.md) · [Changelog](../CHANGELOG.md) · [MIT](../LICENSE) · [第三方许可 / Licenses](../THIRD_PARTY_LICENSES.md) |
| 语言与反馈 · Languages and feedback | [翻译 / Translation](TRANSLATION_GUIDE.md) · [术语 / Glossary](TRANSLATION_GLOSSARY.md) · [贡献 / Contribute](../CONTRIBUTING.md) · [安全 / Security](../SECURITY.md) |

## 遇到问题时 · Get help

- [Windows 安装与升级 / Windows setup](WINDOWS.md) · [文件保存位置 / Where your files go](DATA_FLOW.md)
- [表格与公式 / Table and equation checks](examples/tables.md) · [故障排查 / Troubleshooting](TROUBLESHOOTING.md)

如果问题只在一份文档中出现，请先用虚构数据制作一个最小示例。For a problem with a specific file, replace personal details and share only the smallest example that reproduces it.
