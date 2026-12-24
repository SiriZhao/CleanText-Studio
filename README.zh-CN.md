<p align="center"><img src="assets/logo/cleantext-studio.png" width="72" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>在本地清理文本、将 Markdown 转为可编辑的 Word 文档，逐条审阅 AI 的修改。</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI 状态"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="最新发行版"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-see%20LICENSE-blue.svg" alt="MIT 许可证"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/"><strong>在线打开工作台</strong></a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>下载桌面版</strong></a> · <a href="#快速上手">快速上手</a> · <a href="#cli--mcp">CLI &amp; MCP</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>正式版下载 · v3.5.0</strong></a> · <a href="docs/README.md">指南与示例</a> · <a href="docs/release/v3.5.1.zh-CN.md"><strong>v3.5.1 预告</strong></a></p>

<!-- topic:product -->

粘贴一段聊天记录，或打开 Markdown、TXT、DOCX 文件。对照原文和预览，确认标题、表格和公式，再复制结果或导出文档。清理和转换都在设备上完成，无需账号、API 密钥或模型。

![v3.5.0 文本清理工作区：左侧原文，右侧结构化文档预览](assets/screenshots/current/v3-cleanup-light.png)

<!-- topic:toc -->

## 本页目录

[新功能](#v350-的新功能) · [试着转换一张缺少分隔行的表格](#试着转换一张缺少分隔行的表格) · [核心工作区](#核心工作区) · [产品一览](#产品一览) · [桌面版与网页版](#桌面版与网页版) · [下载与安装](#下载与安装) · [快速上手](#快速上手) · [CLI & MCP](#cli--mcp) · [隐私](#隐私与本地优先) · [架构](#架构) · [质量](#质量与工程) · [常见问题](#常见问题) · [参与贡献](#参与贡献) · [开发者](#开发者)

<!-- topic:whats-new -->

**[v3.5.1 预告](docs/release/v3.5.1.zh-CN.md)** · 导出 Word 时，让带单位的测量值留在原句中。

## v3.5.0 的新功能

- 桌面版和网页版共用 Rust 表格解析器，能恢复部分缺少分隔行的表格，识别代码和公式中的竖线。Word 转换改进了合并单元格、链接和文字样式的保留效果。
- **AI 写作（AI Writing）** 支持单栏专注和双栏审阅。**指令工坊（Prompt Studio）** 从任务描述和模板开始，变量、资产库和审查工具按需展开。
- 用 `cts` 批量转换文档，或用 `cts-mcp` 连接本地客户端。两者都使用桌面版的文档引擎。

[v3.5.0 · EN](docs/release/v3.5.0.en.md) · [v3.5.0 · 中文](release-notes.md) · [更新日志](CHANGELOG.md) · [使用指南 (中文)](docs/USER_GUIDE.md)

<!-- topic:why -->

## 试着转换一张缺少分隔行的表格

在「格式转换」中打开 [field-notes.md](evaluation/showcase/field-notes.md?plain=1)，导出 DOCX，再与[示例 Word 文档](reports/showcase/automation/direct.docx?raw=1)对照。表格应当有 3 行 3 列，代码 `a|b` 留在同一个单元格中。表内的两条公式和表下的求和公式都可以在 Word 里编辑。

[Web · DOCX](reports/showcase/web-field-notes.docx?raw=1) · [Desktop · DOCX](reports/showcase/desktop/desktop.docx?raw=1) · [MCP · DOCX](reports/showcase/automation/agent.docx?raw=1) · [Markdown](reports/showcase/web-field-notes.md?plain=1)

<!-- topic:features -->

## 核心工作区

### 文本清理

控制 Markdown 符号、emoji、断裂的动作标签、独立 URL、段落分隔和公式的处理方式。原文与结果可在纯文本或结构化预览中对比，随后复制或导出为 TXT、Markdown、DOCX。`Ctrl + Enter` 执行处理。清理完全确定，无需 AI 服务。

### 格式转换

两端都能在转换队列中添加最多 100 个文件，切换文件时保留各自的草稿。Markdown、TXT 与 DOCX 可以互转，转换后可查看预览和警告。处理旧版 `.doc` 需要桌面版和本机安装的 LibreOffice。 [Markdown ↔ DOCX](docs/DOCUMENT_CONVERSION.md)

### AI 写作（AI Writing）

- **工具集：** 校对、润色、压缩、扩写、风格改写、翻译、语言修正与自定义指令；高级参数可按工具设置强度、受众、目标、长度与输出结构。
- **内容保护：** 可锁定标题、列表、Markdown 标记、表格与专有名词，避免改写时被压平。
- **选区优先：** 打开*处理选区*后只发送高亮部分；请求预览先展示服务商、模型与体量，再确认发送。
- **审阅修改** 结果落在独立的结果面板，提供对照与差异视图，可逐条接受或拒绝、应用到原文或直接导出。
- **草稿与布局** 切换工作区时草稿保留；专注模式与统一的轻量分隔条让长时间写作保持可读。
- **网页与桌面：** 编辑、组织与导出在浏览器即可完成；模型配置与推理为桌面版功能。

### 指令工坊（Prompt Studio）

- **资产库：** Prompt、模板、项目、档案、策略、测试与工作流，支持搜索、收藏、排序、导入与资产包导出。
- **结构化编辑** 从一个目标出发，快速构建器自动铺好目标、流程、要求与验收标准四个分节；13 种变量类型在装配时填充占位符。
- **90 个内置模板，覆盖 9 个类别**

  编程 Agent (24) · 通用 AI (8) · 深度研究 (10) · 学术研究 (10) · 多 Agent (10) · 图像创作 (8) · Token 与上下文优化 (7) · Agent 配置与技能 (9) · 自定义模板 (4)。

  例如，用编程模板准备缺陷复现步骤，或用学术模板整理审稿回复。模板可供 Codex、Claude Code 等工具使用，应用不会代你调用或控制这些工具。
- **附件与上下文：** 附加文本或文件并选定行区间，配合项目上下文控制送入模型的内容。
- **Token 预算：** 预算默认 8192，装配时估算并分段展示用量，超限时给出分级警告。
- **测试与审查** 静态审查列出问题并可一键修复；断言（`contains:`、`json`、`maxLength:`）+ 测试输入 + 温度 + 第二模型对比用于装配验证。
- **版本与复用：** 修订历史支持字段级 Diff 与恢复；档案、策略与工作流节点沉淀团队约定。
- **两端均可离线使用的功能** 组装、导出与断言无需推理；第二模型对比与实时运行需要桌面版。

### 设置与模型管理

- **外观：** 跟随系统 / 浅色 / 深色主题，12 种界面语言（阿拉伯语为 RTL 布局）。
- **AI 与模型（桌面版）：** 在桌面端分别下载 Qwen3.5-2B 或 Qwen3.5-4B（GGUF）和 llama.cpp 运行时。模型可以在 CPU 上运行，设置页会按硬件推荐规格。
- **服务商（桌面版）：** BYOK 添加 OpenAI、DeepSeek、Anthropic、Gemini 或 OpenAI 兼容端点，密钥进入系统凭据库。
- 桌面端的 AI 联网开关控制模型及运行时下载和云端请求。更新检查有独立开关。
- **存储：** 工作区备份导出 / 导入、缓存清理。
- **关于与更新：** 版本、发行说明、更新渠道（stable/beta）与手动检查。

<!-- topic:showcase -->

## 产品一览

以下为英文界面的网页实测截图。桌面版共用这套界面。

| AI 写作 | 指令工坊 |
| --- | --- |
| ![AI Writing 工作区：校对、润色、压缩、扩写与改写工具并列](assets/screenshots/current/v3-ai-writing.png) | ![指令工坊中的任务、结构化区块和已保存版本](assets/screenshots/current/v3-prompt-studio.png) |

| 用 AI 写作审阅一段文字 | 文本清理（深色主题） |
| --- | --- |
| ![AI 写作中按词审阅修改并选择要保留的内容](assets/screenshots/current/v3-ai-writing-dark.png) | ![深色主题下的文本清理工作区](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>更多视图：格式转换、设置、移动端、阿拉伯语 RTL</summary>

![格式转换工作区：源文件与文档预览](assets/screenshots/current/v3-conversion.png)

![设置工作区：外观与语言选项](assets/screenshots/current/v3-settings.png)

![网页设置中的桌面端模型功能说明](assets/screenshots/current/v3-model-settings.png)

![CleanText Studio · v3.5.0](assets/screenshots/current/v3-about.png)

![手机视口下的 Web 工作台](assets/screenshots/current/v3-mobile.png)

![手机视口下的阿拉伯语 RTL 界面](assets/screenshots/current/v3-arabic-rtl.png)

</details>

<!-- topic:desktop -->

<!-- topic:web -->

## 桌面版与网页版

| 能力 | 桌面版 | 网页版 |
| --- | --- | --- |
| 带规则控制与预览的文本清理 | 支持 | 支持 |
| Markdown、TXT、DOCX 输入输出 | 支持 | 支持 |
| 传统二进制 `.doc` | 支持（需本地 LibreOffice） | 不支持 |
| 多文件处理 | 文件队列（100） | 文件队列（100） |
| 单文件大小限制 | 20 MiB | 20 MiB |
| Word 表格与合并单元格 | 原生表格与受支持的合并 | 导入结构可能被规范化 |
| Word 公式 | 受支持的 OMML 导出后仍可编辑 | 3.5 支持部分 OMML，超出范围时保留文本并提示 |
| AI 写作编辑、草稿、Diff 审阅、导出 | 支持 | 支持 |
| AI 写作模型运行 | 支持（自备模型或服务商） | 不支持 |
| 指令工坊编写与确定性装配 | 支持 | 支持 |
| 第二模型测试与实时推理 | 支持 | 不支持 |
| 本地模型下载与管理 | 支持 | 不支持 |
| 云端服务商（BYOK）配置 | 支持 | 不支持 |
| 工作区数据 | 本地应用存储，跨重装保留（已验证） | 本浏览器存储 |
| 剪贴板与原生文件对话框 | 支持 | 受浏览器权限约束 |
| 更新检查与渠道 | GitHub Releases · stable / beta | `version.json` |
| 语言与主题 | 12 种；浅色、深色、跟随系统 | 12 种；浅色、深色、跟随系统 |

浏览器在本地处理文件，单个文件上限 20 MiB。你可以在网页里编辑草稿、对比修改、组装指令。运行本地模型，或确认后向自选服务商发送请求，需要桌面版。

<!-- topic:download -->

## 下载与安装

<!-- release:begin -->
**CleanText Studio 3.5.0** · [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [最新发行版](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

| 平台 | 发行资产 | 安装方式 |
| --- | --- | --- |
| Windows x64 | [`CleanText-Studio-v3.5.0-Windows-x64-Setup.exe`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Windows-x64-Setup.exe) | 运行安装程序，可选择仅当前用户或全部用户；在 Windows 设置中卸载 |
| macOS Apple Silicon（arm64） | [`CleanText-Studio-v3.5.0-macOS-arm64.dmg`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-macOS-arm64.dmg) | 打开 DMG，将应用拖入“应用程序”；删除即卸载 |
| Linux x86_64（Ubuntu 24.04） | [`CleanText-Studio-v3.5.0-Linux-x86_64.deb`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Linux-x86_64.deb) | `sudo apt install ./CleanText-Studio-v3.5.0-Linux-x86_64.deb`；用包管理器卸载 |
| 离线 Web 归档 | [`CleanText-Studio-v3.5.0-Web.zip`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Web.zip) | 解压后通过本地 HTTP 服务挂载到 `/CleanText-Studio/`。 |

**Python 3.12 · CLI & MCP**

[Windows x64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-win_amd64.whl) · [macOS 15+ arm64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-macosx_15_0_arm64.whl) · [Linux x86_64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-linux_x86_64.whl)

Windows 安装包未签名；macOS 包为 ad-hoc 签名且未公证，系统可能弹出安全警告。请确认下载来自官方发行页并核验校验和，不要为此关闭系统防护。首次启动时，仅在计划下载模型或使用云端服务商时允许应用联网。

请使用同批发行的 [`SHA256SUMS.txt`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/SHA256SUMS.txt) 校验完整性。Windows PowerShell 示例：

```powershell
Get-FileHash .\CleanText-Studio-v3.5.0-Windows-x64-Setup.exe -Algorithm SHA256
```

校验和只能证明文件与发布值一致，不是代码签名。参见[发行与构建说明](docs/RELEASE.md)。

<!-- topic:getting-started -->

## 快速上手

### 在浏览器里体验

1. 打开 [CleanText Studio 网页工作台](https://sirizhao.github.io/CleanText-Studio/)，无需账号与 API Key。
2. 在侧边栏选择**文本清理**或**格式转换**。
3. 粘贴文本，或打开不超过 20 MiB 的 Markdown、TXT、DOCX 文件。
4. 点击**开始清洗**或**开始转换**，查看预览与诊断，然后复制或下载。

粗体字样即应用内的界面标签；应用提供十二种语言。

### 清理从 AI 工具复制的文本

打开**文本清理**，粘贴草稿，按来源选择规则并执行。在预览中核对标题、列表、URL 与公式，再复制或导出。导出结果未经复核前请保留原稿。

### 把 Markdown 变成可编辑的 Word 文件

在**格式转换**中添加 `.md` 文件，目标选 DOCX，选择结构预设并转换。查看摘要与警告后导出，再到 Word 中打开；若有表格或公式被简化，诊断会如实报告。

### 用 AI 写作审阅一段文字

选中一段原文，发送到「AI 写作」。在浏览器里可从原文创建修订稿，直接编辑结果。桌面端还可选择「校对」并用模型生成。打开差异视图，逐项取舍后再应用到原文。

### 在指令工坊构建 Prompt

描述任务，选择模板，创建指令。先预览组装后的全文，再运行静态审查。用 `Ctrl+S` 或 `⌘S` 保存快照，之后可在版本记录里对比或恢复。

### 准备 Agent 工作流上下文

在格式转换中使用**面向 AI 代理的 Markdown**（Agent-ready）预设重排编号步骤，同时保留代码围栏、路径与指令，再把结果粘贴给你的编码 Agent。该预设是确定性的，不调用也不控制任何 Agent。

### 配置模型（桌面版）

打开**设置与关于 → AI 与模型**下载本地 Qwen3.5 模型（附带硬件推荐），或在**服务商**中添加自己的 OpenAI、DeepSeek、Anthropic、Gemini 或 OpenAI 兼容 Key。

### CLI & MCP

在 Python 3.12 虚拟环境中安装对应平台的 wheel。使用本地服务时加上 `mcp` 扩展。桌面安装器不会将这些命令写入 PATH。请在仓库根目录运行示例，输出文件名应尚未使用。

```sh
cts inspect evaluation/showcase/field-notes.md
cts convert evaluation/showcase/field-notes.md -o notes.docx
cts inspect notes.docx
```

[`cts` · `cts-mcp`](docs/AUTOMATION.md) · [`field-notes.md`](evaluation/showcase/field-notes.md) · [`showcase_automation.py`](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/scripts/showcase_automation.py)

<!-- topic:scenarios -->

## 适合谁

| 你的角色 | 典型任务 | 顺手的一步 |
| --- | --- | --- |
| 文档工具新手 | 去掉复制带来的生硬换行 | 粘贴文本、看预览、复制已核对的结果 |
| 学生 | 整理课堂笔记与资料 | 保留标题与列表，导出可编辑 DOCX |
| 研究者 | 把受支持的公式与表格搬进 Word | 桌面版转换并复核公式/表格诊断 |
| 办公场景 | 清理会议纪要与报告 | 打开 TXT、Markdown 或 DOCX，核对结构后导出 |
| 写作与出版 | 在常用格式之间迁移稿件 | 分享前用文档预览对照 |
| AI 辅助写作 | 安全地校对或改写段落 | 审阅 Diff，选择性接受修改 |
| Prompt 工程 | 构建并测试可复用的任务 Prompt | 交付前跑静态审查与断言 |
| 编码 Agent 用户 | 准备任务指令与项目上下文 | 导出 Agent-ready Markdown，核对代码与路径 |
| 软件开发 | 整理规格与仓库笔记 | 保持标题、链接、列表与代码块可读 |
| 本地模型用户 | 文本不外发也能校对 | 先下载模型和运行时，再离线使用 Qwen3.5 |

<!-- topic:conversion -->

## 格式矩阵

下表按客户端列出各来源支持的转换目标。二进制 `.doc` 是更古老的 Word 格式，并不是 DOCX 的别称。

| 来源 | 桌面版目标 | 网页版目标 | 说明 |
| --- | --- | --- | --- |
| Markdown | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 解析后用于结构化预览与导出 |
| TXT | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 结构识别取决于内容与预设 |
| DOCX | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 浏览器导入可能简化 Word 专有对象 |
| 二进制 `.doc` | 配合本地 LibreOffice 转 Markdown、TXT、DOCX | 不支持 | 需要另行安装本地 LibreOffice |

桌面版转换基于结构化文档树，可保留原生表格、受支持的合并单元格与识别出的公式；页眉页脚、文本框、批注、域、脚注、图片、复杂表格布局或不受支持的公式可能无法完整往返。任何格式组合都不保证像素级一致的转换。

<!-- topic:examples -->

## 实际效果

确定性的 Agent-ready 预设只重排可识别的编号步骤，不改变含义：

```text
1. 项目目标
描述受众与范围。
2. 约束
保持源文件不变。
```

```markdown
# 项目目标
描述受众与范围。
## 约束
保持源文件不变。
```

在指令工坊中，一个*修复缺陷*模板会从你的变量装配目标、流程、要求与验收标准，附上选定的代码区间，对照预算给出 Token 估算，并在交付前运行 `contains:复现步骤` 之类的断言。

<!-- topic:privacy -->

## 隐私与本地优先

- **默认在你的设备上运行：** 清理、结构化预览、转换、确定性 Prompt 装配、静态审查与导出都不需要账号、密钥或网络。
- **浏览器把文件留在浏览器：** 网页版 Worker 在本地处理所选文件，流程不上传内容；但加载托管页面仍会联系其宿主。
- 确认云端请求前，检查服务商、模型和选中的内容。指令可能包含你从附件中选取的文字。
- **密钥留在系统：** API 密钥写入操作系统凭据库（受支持时），或仅存于当前会话，绝不落入设置 JSON。
- **云端服务商留存什么** 取决于其条款与隐私政策；敏感内容扫描尽力而为，发送前请自行复核文本。
- **本地模型**在你的机器上完成推理；模型权重单独下载、以固定 SHA-256 校验，并遵循各自的 Apache-2.0 条款。
- **数据都在本地：** 桌面版工作区数据存于应用存储（已验证跨重装保留），网页版数据存于当前浏览器。无遥测，也没有 CleanText Studio 账号。

延伸阅读：[隐私说明](docs/PRIVACY.md)、[AI 数据处理](docs/AI_PRIVACY.md)、[API 配置](docs/API_CONFIGURATION.md)。

<!-- topic:architecture -->

## 架构

以下架构与测试记录对应 [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0)。

桌面与网页共用 React 和 TypeScript 界面。Tauri 2 桌面端通过 JSON Lines 调用 Python 引擎。浏览器在 Worker 中运行编译为 WebAssembly 的 Rust 表格解析器，CLI 和 MCP 服务调用同一内核的本机库。 [Rust · WASM](docs/architecture/structure-core.md)

```mermaid
flowchart LR
    UI[React 工作台界面<br/>TypeScript + Vite] --> SHELL{运行外壳}
    SHELL -->|桌面版| TAURI[Tauri 2 Rust 宿主]
    TAURI -->|JSON Lines| SIDECAR[Python 3.12 sidecar<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|网页版| WORKERS[Web Worker<br/>浏览器内清理与转换]
    SIDECAR --> MODELS[本地模型 llama.cpp<br/>GGUF + 固定 SHA-256]
    SIDECAR --> CLOUD[BYOK 服务商<br/>OpenAI · DeepSeek · Anthropic · Gemini · 兼容端点]
    CLI["cts / cts-mcp"] --> PY["Python"]
    PY --> NATIVE["cts-structure · Rust"]
    SIDECAR --> NATIVE
    WORKERS --> WASM["cts-structure · WebAssembly"]
```

```text
web/src/                 React 界面、TypeScript Worker、本地化
web/src-tauri/           Rust/Tauri 2 桌面宿主
web/src-tauri/python/    与 Python sidecar 的 JSON Lines 桥接
src/cleantext_studio/    Python 引擎：cleaners、document、math、intelligence、llm
engine/                  Rust · cts-structure · WASM
evaluation/              指令工坊确定性评测用例
```

旧的 PySide6 桌面应用（`python -m cleantext_studio.main`）是 v2.x 的历史实现，仅保留用于核心回归覆盖，不是 v3.5.0 桌面产品的入口。

<!-- topic:quality -->

## 质量与工程

[v3.5.0 · CI](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50100053589) · [Web](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50103973285) · [Windows](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-windows-installer-acceptance.json) · [macOS](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-macos-dmg-acceptance.json) · [Linux](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-linux-deb-acceptance.json)

- Python 3.12 · pytest · Vitest (77) · Playwright (Chromium, Firefox, WebKit, Mobile WebKit)
- 指令工坊确定性评测：152/152 通过（`evaluation/intelligence_cases.json`）。它度量的是规则行为，不是真实模型的输出质量。
- 十二份翻译目录共 929 个键；界面语言一致性、用户可见字符串审计、冻结清洗行为与依赖安全审查全部在 CI 中执行。
- 发行页提供 Windows、macOS、Linux 安装验收记录、各平台构建清单、SHA-256 校验值和 Web 软件物料清单。

<!-- topic:faq -->

## 常见问题

**一定要准备模型或 API Key 吗？**

不需要。清理、转换、预览与导出都是本地确定性流程；只有 AI 推理才需要本地模型或你的云端 Key。

**网页版会上传我的文档吗？**

不会上传文档内容，处理在浏览器 Worker 内完成。但打开托管页面这一行为仍会联系 GitHub Pages 宿主，需要完全离线请使用桌面版或下载 Web 归档自行托管。

**网页版和桌面版的转换一样吗？**

两端都能把支持的公式导出为可编辑的 Word 公式。网页版支持部分 OMML，遇到不支持的表达式时会保留文本并提示。复杂 Word 文档建议用桌面版核对。

**导出的 Word 文档为什么和预期不一样？**

Word 可能包含 Markdown 或转换器无法表达的版式与对象。请查看诊断与[格式说明](docs/DOCUMENT_CONVERSION.md)，并在 DOCX 编辑器中检查导出结果。

**为什么系统会对安装包发出警告？**

Windows 包未签名，macOS 包为 ad-hoc 签名且未公证。请从官方发行页下载并校验 SHA256，按系统指引操作，不要关闭系统防护。

**如何切换语言、主题与更新渠道？**

在**设置与关于**中选择主题（跟随系统/浅色/深色）与十二种界面语言；桌面版更新检查按 stable 或 beta 渠道进行，并链接对应平台资产及其校验和。

<!-- topic:contribute -->

## 参与贡献

不写代码也能帮忙：试用一条工作流、分享真实用例、提交可复现的问题，或指出某句翻译别扭——文档与本地化同样是贡献。

1. 先查[现有 issues](https://github.com/SiriZhao/CleanText-Studio/issues) 与 pull request；较大的改动请先讨论。
2. 报告缺陷请附应用版本、操作系统、复现步骤与期望/实际结果，可用 [bug 模板](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml)。
3. 翻译改进请遵循[翻译指南](docs/TRANSLATION_GUIDE.md)与[术语表](docs/TRANSLATION_GLOSSARY.md)；产品名、格式名、命令与 URL 保持原样。
4. 欢迎按[贡献指南](CONTRIBUTING.md)修订文档、翻译与示例。

请不要在公开 issue 中附带私密文档、API Key、个人信息或未脱敏日志。安全漏洞请通过 [SECURITY.md](SECURITY.md) 私下报告。一颗 [GitHub star](https://github.com/SiriZhao/CleanText-Studio) 能帮更多人找到这个项目。

<!-- topic:developer -->

## 开发者

> 请在 [v3.5.0 历史源码](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0)中执行下列构建命令。当前分支提供发行资料、指南和示例，后续开发在独立仓库进行。已有 MIT 权利保持不变。 [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)

正式发行的桌面应用是 Tauri 2（Rust）承载 React/TypeScript 工作台，并以 JSON Lines 挂接 Python 3.12 sidecar。CI 固定 Node.js 24.14.0 与 Rust stable。

Web 开发，位于 `web/`：

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # Vite 开发服务器（web 模式）
npm run typecheck && npm test && npm run build
npx playwright install chromium firefox webkit
npm run e2e        # Playwright，Chromium/Firefox/WebKit
```

桌面开发，先在仓库根目录，再进入 `web/`：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,mcp]" -c requirements.lock -c requirements-mcp.lock
cd web
rustup target add wasm32-unknown-unknown
npm ci
python src-tauri/build_sidecar.py   # 构建当前平台的原生 sidecar
npm run tauri:dev                    # 运行桌面应用
npm run tauri:build                  # 打包安装器
```

Windows 桌面构建依赖 WebView2 与 MSVC，安装器需要 Inno Setup。核心检查是 `ruff check .`、`mypy src` 与 `python -m pytest`；CI 另有人工智能本地化、冻结清洗、转换回归、依赖安全与各平台打包门禁。历史 PySide6 应用（`python -m cleantext_studio.main`）仅用于核心回归，不是 v3.5.0 产品入口。

<!-- topic:limitations -->

## 已知限制

- 结构化转换不保证无损或像素级往返，请复核诊断并在目标应用中打开重要导出。
- 桌面版 `.doc` 转换依赖本地安装的 LibreOffice。
- 只有受支持的公式能解析为可编辑 Word 公式，畸形或不受支持的表达式需要人工复核。
- 云端请求受你的服务商可用性、条款与计费影响。
- Windows 安装包未签名；macOS 包为 ad-hoc 签名且未公证。
- 指令工坊的确定性评测度量规则行为，不代表真实模型输出质量。

<!-- topic:license -->

## 项目信息

CleanText Studio 以 [MIT 许可证](LICENSE)分发。项目沿革见[更新日志](CHANGELOG.md)，漏洞报告见[安全政策](SECURITY.md)，依赖署名见[第三方许可证](THIRD_PARTY_LICENSES.md)与[声明文件](THIRD_PARTY_NOTICES.md)，构建产物见 [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases)。模型权重为 Apache-2.0 许可并单独下载。维护者：SiriZhao。欢迎提交聚焦的缺陷报告、文档改进与本地化贡献。
