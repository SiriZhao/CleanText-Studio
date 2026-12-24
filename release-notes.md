# 发行记录 · Releases

[下载与校验 / Downloads](docs/RELEASE.md) · [更新日志 / Changelog](CHANGELOG.md) · [历史发行版 / All releases](https://github.com/SiriZhao/CleanText-Studio/releases)

## v3.5.1 预告 · Preview

**[阅读中文预告](docs/release/v3.5.1.zh-CN.md) · [Read the preview in English](docs/release/v3.5.1.en.md)**

导出 Word 时，句子里的测量值和单位将保留为正文，独立公式仍可编辑。Windows、macOS 和 Linux 将在同批安装验收后联合发行。当前正式版为 [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0)。

Measurements will stay in the sentence on Word export, with standalone equations still editable. Windows, macOS and Linux will ship together after installation checks. [v3.5.0 remains the current download](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0).

---

## CleanText Studio v3.5.0

[在线使用](https://sirizhao.github.io/CleanText-Studio/) · [用户指南](docs/USER_GUIDE.md) · [English release notes](docs/release/v3.5.0.en.md)

### 写作与指令工坊

- **AI 写作**支持将选中的段落直接送入原文区。可拖动分隔线或用键盘调整两栏宽度，进入专注模式编辑单栏。完成修改后，按字、词或行查看差异，逐项取舍，再应用到原文。
- **指令工坊**从一句任务描述或模板开始。编辑、预览与审查可按需切换，变量和项目设置收进工具面板。用 Ctrl+S 或 ⌘S 保存快照，后续可回看和恢复。
- **浏览器端**支持手动改稿、复制指令与导出。需要模型生成时，请在桌面端配置本地模型或自带密钥的云服务。

### 文档转换与自动化

- 桌面与 Web 共用 Rust 表格解析内核。可恢复部分缺少分隔行的表格，保留行内代码和公式中的竖线。
- 改进 Word 合并单元格、文本样式、链接和可编辑公式的转换。Web 支持部分 OMML 公式，复杂文档建议使用桌面端并查看转换提示。
- 使用平台对应的 Python wheel 可运行本地命令行工具 `cts`，安装 MCP 扩展后可使用 `cts-mcp`。参阅[自动化指南](docs/AUTOMATION.md)。

### 下载

| 平台 | 文件 |
| --- | --- |
| Windows x64 | `CleanText-Studio-v3.5.0-Windows-x64-Setup.exe` |
| macOS Apple Silicon | `CleanText-Studio-v3.5.0-macOS-arm64.dmg` |
| Ubuntu 24.04 x86_64 | `CleanText-Studio-v3.5.0-Linux-x86_64.deb` |
| 离线部署 | `CleanText-Studio-v3.5.0-Web.zip` |

Web 归档解压后通过本地 HTTP 服务挂载到 `/CleanText-Studio/`。Windows 安装器未签名，macOS 构建未要求 Apple 公证。下载后可用 `SHA256SUMS.txt` 校验文件，用各平台的构建清单核对源码提交和版本标签。
