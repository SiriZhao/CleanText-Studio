# v3.1.0-rc.1 · 本地候选版

[安装与兼容性](docs/release/v3.1.0-rc.1.en.md) · [文档处理演示](docs/showcase.md) · [CLI / MCP](docs/AUTOMATION.md)

以下为已发布版本的历史说明。

# CleanText Studio v3.0.0 发行说明

> v3.0.0 是正式发行版本。三个桌面安装包的原生安装、启动、升级与卸载验收均已在 GitHub Actions 的 Windows、macOS 15 与 Ubuntu 24.04 原生运行器上通过，并由本发行工作流在带标签的提交上再次验证。
>
> 全部安装包及其校验文件见本 [GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0)。

## 本版内容

- 文本清理与结构化预览继续全程本地处理，清理结果可导出为 UTF-8 TXT、结构化 Markdown 或 Word DOCX。
- 文档转换覆盖 Markdown、TXT、DOCX；传统二进制 DOC 由桌面版通过本地 LibreOffice 桥接处理。
- AI 写作与指令工坊为正式工作区。云端请求使用用户自行配置的服务商与 API Key；本地模型在「设置和关于 → AI 与模型」中按需获取。
- 设置和关于集中管理语言、主题、模型、存储与更新入口。没有模型时仍可编辑文本、转换文档并使用不依赖推理的指令功能。
- AI 写作工作区采用与文本清理一致的轻量宽度调节条，拖动与编辑器状态保持不变。

## 真实界面

以下截图来自 v3.0.0 浏览器工作台。

![v3.0.0 浅色文本清理工作区](assets/screenshots/v3.0.0/cleanup-light.png)

![v3.0.0 深色 AI 写作工作区](assets/screenshots/v3.0.0/ai-writing-dark.png)

## 桌面安装包

自 v3.0.0 起，桌面发行仅提供标准安装包，不再提供便携 ZIP、macOS ZIP 或 Linux tar.gz。旧版便携包与归档仍可在 [GitHub 历史发行版](https://github.com/SiriZhao/CleanText-Studio/releases) 中获取。

| 平台 | 格式 | 文件名 |
| --- | --- | --- |
| Windows x64 | Inno Setup EXE | `CleanText-Studio-v3.0.0-Windows-x64-Setup.exe` |
| macOS Apple Silicon (arm64) | DMG | `CleanText-Studio-v3.0.0-macOS-arm64.dmg` |
| Linux amd64（Ubuntu 24.04） | Debian 安装包 | `CleanText-Studio-v3.0.0-Linux-x86_64.deb` |

在线 Web 工作台继续使用：https://sirizhao.github.io/CleanText-Studio/ 。离线 Web 归档为 `CleanText-Studio-v3.0.0-Web.zip`。

每个安装包都附带 `BUILD_MANIFEST.json`，标明精确的源码提交与标签；发行资产清单含 `SHA256SUMS.txt`。

## 验证状态

- Windows：安装器全新安装、自定义路径、含空格路径、受保护旧路径的显式恢复、从已验证的 v2.5.5-r1 载荷升级、安装后启动与核心冒烟、卸载与重装、以及跨卸载/重装的 Prompt Studio IndexedDB 数据保留，均在原生运行器通过。
- macOS：DMG 挂载与安装、已安装应用与 sidecar 架构检查、安装版清理冒烟、启动与移除、数据保留，均在原生运行器通过。安装包未签名、未公证，系统可能显示安全提示。
- Linux：DEB 结构与已安装 x86_64 二进制检查、安装版清理冒烟、安装与启动、数据保留与卸载，均在 Ubuntu 24.04 原生运行器通过。
- 软件质量门禁：前端类型检查与生产构建、55 项 Vitest 用例、Python 全量测试套件（覆盖率 91.5%，达到 90% 门槛）、确定性指令工坊评测 152/152、12 份多语言 README 质量、897 个翻译键一致性、版本一致性均通过。
- Windows 安装包未签名；macOS 安装包未签名且未公证。下载后请用同一 Release 的 `SHA256SUMS.txt` 校验，请勿因此关闭系统安全保护。
- 本地模型权重下载与真实云端推理依赖用户自备的服务商与密钥，不在 CI 自动化验收范围内，需按实际环境单独验证。

## English

> v3.0.0 is the stable release. Native install, launch, upgrade, and uninstall acceptance passed for all three desktop installers on GitHub Actions' native Windows, macOS 15, and Ubuntu 24.04 runners, and this release workflow re-verifies them on the tagged commit.

This release keeps fully local text cleanup with structured preview and export to UTF-8 TXT, Markdown, or Word DOCX. Document conversion covers Markdown, TXT, and DOCX, with legacy binary DOC handled on desktop through a local LibreOffice bridge. AI Writing and Prompt Studio are shipped workspaces: cloud requests use the user's own provider and API key, and local models are fetched from Settings & About on demand. AI Writing now uses the same lightweight width separator as the other workspaces, with full drag behavior and editor state preserved.

From v3.0.0, desktop distribution ships standard installers only: a Windows x64 Inno Setup EXE, a macOS arm64 DMG, and a Linux x86_64 DEB for Ubuntu 24.04, plus an offline Web ZIP. Earlier portable ZIP, macOS ZIP, and Linux tar.gz builds remain in the release history. Each package carries a `BUILD_MANIFEST.json` with its exact source commit and tag, and the release includes `SHA256SUMS.txt`.

Windows packages are unsigned. The macOS package is unsigned and not notarized, so the system may show a security warning. Verify downloads against `SHA256SUMS.txt` and do not disable system protections. Local model downloads and real cloud inference depend on the user's own provider and key and are outside the automated CI acceptance.

See the browser captures of [Cleanup in light theme](assets/screenshots/v3.0.0/cleanup-light.png) and [AI Writing in dark theme](assets/screenshots/v3.0.0/ai-writing-dark.png).

## Historical v2.5.5 revision 1

The application version remains **2.5.5**. Packages labeled `v2.5.5-r1` are built from the separately annotated revision tag. The original `v2.5.5` tag and its assets are unchanged. Each package's `BUILD_MANIFEST.json` identifies the exact source commit.

- **Desktop:** File conversion is now a main-window workspace with paired source and result cards. Navigating between conversion, cleanup, AI, and settings preserves document state.
- **Desktop and Web:** A compact Settings workspace separates interface language and theme. Both follow the system by default and remember explicit selections. The redundant brand header is gone.
- **Web:** The browser workspace supports the same 12 interface languages, including Arabic RTL. Cleanup results export locally as UTF-8 TXT, structured Markdown, or Word DOCX. About & help explains browser limitations and links to current desktop packages.

Legacy binary `.doc` conversion requires the desktop app and a local LibreOffice installation. The Web preview displays LaTeX as text. Windows installers are unsigned. macOS packages are unsigned and not notarized. Verify downloads with `SHA256SUMS.txt`.
