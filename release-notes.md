# CleanText Studio v3.0.0 候选发行说明

> v3.0.0 是未发布的源码候选版，三个桌面安装包的完整原生验收均待完成。
>
> 已发布版本的资产见 [GitHub 最新发行版](https://github.com/SiriZhao/CleanText-Studio/releases/latest)。

## 候选范围

- 文本清理与结构化预览继续支持本地处理。
- 文档转换继续覆盖 Markdown、TXT、DOCX，传统二进制 DOC 由桌面版的本地 LibreOffice 桥接处理。
- AI 写作和指令工坊提供候选工作区。云端请求需要用户配置自己的服务商和 API Key，本地模型需要在「设置和关于 → AI 与模型」中按需获取。
- 设置和关于集中处理语言、主题、模型、存储与更新入口。没有模型时仍可编辑文本、转换文档和使用不依赖推理的指令功能。

## 真实预览

以下截图来自 v3.0.0 浏览器工作台。

![v3.0.0 候选版的浅色文本清理工作区](assets/screenshots/v3.0.0/cleanup-light.png)

![v3.0.0 候选版的深色 AI 写作工作区](assets/screenshots/v3.0.0/ai-writing-dark.png)

## 桌面安装包计划

| 平台 | 候选格式 | 计划文件名 |
| --- | --- | --- |
| Windows x64 | Inno Setup EXE | `CleanText-Studio-v3.0.0-Windows-x64-Setup.exe` |
| macOS arm64 | DMG | `CleanText-Studio-v3.0.0-macOS-arm64.dmg` |
| Linux amd64（Ubuntu 24.04） | Debian 安装包 | `CleanText-Studio-v3.0.0-Linux-x86_64.deb` |

从 v3.0.0 起，桌面发行仅提供标准安装包。旧版便携包和归档可在 [GitHub 历史发行版](https://github.com/SiriZhao/CleanText-Studio/releases) 中查找。

可继续使用 [在线 Web 工作台](https://sirizhao.github.io/CleanText-Studio/)。计划中的离线 Web 归档为 `CleanText-Studio-v3.0.0-Web.zip`。

## 验证状态

本地已编译未签名的 Windows 正式安装器。此前使用随机诊断 AppId 的测试覆盖隔离 fixture。正式包仍需在目标系统上完整验证全新安装、启动、升级、卸载、重装以及数据保留。

模型下载和候选原生二进制上的 AI 推理需要单独验收。测试数、覆盖率、SHA256、签名和资产清单以最终发布记录为准。

## English

> Unreleased v3.0.0 source candidate. Full native acceptance is pending for all three desktop installers.

The candidate keeps local text cleanup and structured preview, document conversion for Markdown, TXT, and DOCX, and desktop-only legacy binary DOC conversion through a local LibreOffice bridge. AI Writing and Prompt Studio are candidate workspaces. Cloud requests require the user’s own provider and API key. Local models are obtained from Settings & About → AI and models when needed.

The desktop plan covers a Windows x64 Inno Setup EXE, a macOS arm64 DMG, and a Linux amd64 DEB for Ubuntu 24.04. The online Web workspace continues, and an offline Web ZIP is planned. Published packages are listed on the [latest GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest).

Local Windows evidence covers an unsigned release installer build and earlier tests with an isolated diagnostic AppId. Full native acceptance and final release evidence are pending.

See the browser captures of [Cleanup in light theme](assets/screenshots/v3.0.0/cleanup-light.png) and [AI Writing in dark theme](assets/screenshots/v3.0.0/ai-writing-dark.png).

## Historical v2.5.5 revision 1

The application version remains **2.5.5**. Packages labeled `v2.5.5-r1` are built from the separately annotated revision tag. The original `v2.5.5` tag and its assets are unchanged. Each package's `BUILD_MANIFEST.json` identifies the exact source commit.

- **Desktop:** File conversion is now a main-window workspace with paired source and result cards. Navigating between conversion, cleanup, AI, and settings preserves document state.
- **Desktop and Web:** A compact Settings workspace separates interface language and theme. Both follow the system by default and remember explicit selections. The redundant brand header is gone.
- **Web:** The browser workspace supports the same 12 interface languages, including Arabic RTL. Cleanup results export locally as UTF-8 TXT, structured Markdown, or Word DOCX. About & help explains browser limitations and links to current desktop packages.

Legacy binary `.doc` conversion requires the desktop app and a local LibreOffice installation. The Web preview displays LaTeX as text. Windows installers are unsigned. macOS packages are unsigned and not notarized. Verify downloads with `SHA256SUMS.txt`.
