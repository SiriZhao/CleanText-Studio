<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>本地优先的开源智能文本工作台，覆盖文本清理、文档转换、AI 写作与 Prompt 工程。</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI 状态"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="最新发行版"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/SiriZhao/CleanText-Studio" alt="MIT 许可证"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">在线打开工作台</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">下载桌面版</a> · <a href="docs/USER_GUIDE.md">使用指南</a></p>

<!-- release:begin -->
**CleanText Studio 3.5.0** · [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [最新发行版](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->

![v3.5.0 文本清理工作区：左侧原文，右侧结构化文档预览](assets/screenshots/current/v3-cleanup-light.png)

CleanText Studio 把粘贴的文本和工作文档整理成干净的 Markdown、TXT 和 Word 文件，然后继续做普通清理工具做不到的事。五个相互衔接的工作区全部在你的设备上运行：**文本清理**提供规则控制与并排审阅；**格式转换**保真处理 Word 表格与公式；**AI 写作（AI Writing）**负责校对、润色、改写并以 Diff 审阅把关；**指令工坊（Prompt Studio）**用于构建、测试和版本化管理结构化 Prompt；**设置与关于**统一管理模型、服务商、语言、主题、存储与更新。

只有在你配置了自己的服务商并逐次确认请求后，才会发生云端调用。核心流程无需账号、无需 API Key，也无需下载模型。

[**在浏览器中试用**](https://sirizhao.github.io/CleanText-Studio/) · [**下载桌面版**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [阅读使用指南](docs/USER_GUIDE.md)

如果 CleanText Studio 对你的工作有帮助，欢迎[给项目加一颗星](https://github.com/SiriZhao/CleanText-Studio)，让更多人发现它。

<!-- topic:toc -->

## 本页目录

[新功能](#v350-的新功能) · [核心工作区](#核心工作区) · [产品一览](#产品一览) · [桌面版与网页版](#桌面版与网页版) · [下载与安装](#下载与安装) · [快速上手](#快速上手) · [隐私](#隐私与本地优先) · [架构](#架构) · [质量](#质量与工程) · [常见问题](#常见问题) · [参与贡献](#参与贡献) · [开发者](#开发者)

<!-- topic:whats-new -->

## v3.5.0 的新功能

在 AI 写作中逐处取舍修改，确认后再应用到原文。指令工坊从任务描述和模板开始，资产库、变量和审查工具按需展开。

恢复缺少分隔线的表格，将支持的公式导出为可编辑的 Word 对象。源码版新增 Rust/WASM 共享扫描器、CLI 和本地 MCP 服务。

[CLI / MCP](docs/AUTOMATION.md) · [Showcase](docs/showcase.md) · [Rust / WASM](docs/architecture/structure-core.md) · [v3.5.0 (EN)](docs/release/v3.5.0.en.md)

- **AI 写作（AI Writing）** — 校对、润色、压缩、扩写、风格改写、翻译与自定义指令，支持逐工具参数、内容保护、仅处理选中文本，所有修改先进 Diff 审阅再落到正文。
- **指令工坊（Prompt Studio）** — 结构化 Prompt 工作台：9 大类 90 个内置模板、分节与变量、附件选区、Token 预算、静态审查、断言、第二模型对比、版本历史与资产导入导出。
- **本地模型管理** — 按硬件推荐规格，内置 Qwen3.5-2B 与 Qwen3.5-4B GGUF 下载（SHA-256 校验固定）、进度与取消、可选存储目录，推理走随附的 llama.cpp 运行时。
- **云端服务商（BYOK）** — 支持 OpenAI、DeepSeek、Anthropic、Gemini 及任意 OpenAI 兼容端点。密钥存放在操作系统凭据库或仅存于当前会话，绝不写入设置文件。
- **一键切断全部网络** — 关闭网络开关后，模型下载与所有云端请求同时停止。
- **更新渠道** — stable 与 beta 双渠道，对照 GitHub Releases 校验平台资产与校验和。
- **更轻盈的工作台** — 各工作区统一使用轻量宽度分隔条，切换页面时草稿保留，指令工坊数据可跨重装恢复（Windows 验收记录可查）。
- **三平台正式发行** — Windows x64 安装程序、macOS arm64 DMG、Linux x86_64 DEB，外加离线 Web ZIP；每个包都带构建清单，CI 覆盖原生安装、启动、升级与卸载验收。

<!-- topic:why -->

## 为什么是这种形态

从浏览器、聊天窗口或 AI 工具复制出来的文本，往往带着断裂的换行、多余的 Markdown 符号和混乱的列表。在 Word 里，一个标题、一个表格单元格或一条公式并不只是一串字符，纯粹的查找替换无法可靠区分有用结构与格式噪音。CleanText Studio 的做法是先把文档建模：标题、列表、表格、链接、代码和受支持的公式在预览中保持可见，在格式允许的范围内跨越转换存活，导出时成为原生 Word 表格与可编辑的 OMML 公式。

同样的结构化视角延续到 AI 环节。写作请求会先展示将要发送的内容，结果以可审阅的 Diff 返回；Prompt 由分节、变量与选定上下文组装，Token 预算一目了然。除非你配置了服务商并确认发送，任何文本都不会离开你的设备。

<!-- topic:features -->

## 核心工作区

### 文本清理

控制 Markdown 符号、emoji、断裂的动作标签、独立 URL、段落分隔和公式的处理方式。原文与结果可在纯文本或结构化预览中对比，随后复制或导出为 TXT、Markdown、DOCX。`Ctrl + Enter` 执行处理。清理完全确定，无需 AI 服务。

### 格式转换

Markdown、TXT、DOCX 在两端均可互相转换。桌面版额外提供文件队列、经本地 LibreOffice 桥接的传统 `.doc` 支持、含合并单元格的原生 Word 表格，以及可导出为可编辑 Word 公式的识别结果（LaTeX 风格或 OMML）。诊断信息会标记需要人工复核的内容；转换不承诺像素级版式复现。细节见[转换指南](docs/DOCUMENT_CONVERSION.md)。

### AI 写作（AI Writing）

- **工具集：** 校对、润色、压缩、扩写、风格改写、翻译、语言修正与自定义指令；高级参数可按工具设置强度、受众、目标、长度与输出结构。
- **内容保护：** 可锁定标题、列表、Markdown 标记、表格与专有名词，避免改写时被压平。
- **选区优先：** 打开*处理选区*后只发送高亮部分；请求预览先展示服务商、模型与体量，再确认发送。
- **审阅而非覆盖：** 结果落在独立的结果面板，提供对照与 Diff 视图，可逐条接受或拒绝、应用到原文或直接导出。
- **状态可靠：** 切换工作区时草稿保留；专注模式与统一的轻量分隔条让长时间写作保持可读。
- **网页与桌面：** 编辑、组织与导出在浏览器即可完成；模型配置与推理为桌面版功能。

### 指令工坊（Prompt Studio）

- **资产库：** Prompt、模板、项目、档案、策略、测试与工作流，支持搜索、收藏、排序、导入与资产包导出。
- **结构化构建：** 从一个目标出发，快速构建器自动铺好目标、流程、要求与验收标准四个分节；13 种变量类型在装配时填充占位符。
- **90 个内置模板、9 大类别：** 编码（实现功能、修复缺陷、架构评审、重构、测试、代码审查）、研究（综述、论文论点、审稿回复、方法评审）、多 Agent 协作、Codex 与 Claude Code 类开发任务、图像生成、Token 优化、通用助手与自定义模板。模板为外部编码 Agent 准备任务说明，应用本身不调用、不控制、也不官方集成任何 Agent。
- **附件与上下文：** 附加文本或文件并选定行区间，配合项目上下文控制送入模型的内容。
- **Token 预算：** 预算默认 8192，装配时估算并分段展示用量，超限时给出分级警告。
- **质量闸门：** 静态审查列出问题并可一键修复；断言（`contains:`、`json`、`maxLength:`）+ 测试输入 + 温度 + 第二模型对比用于装配验证。
- **版本与复用：** 修订历史支持字段级 Diff 与恢复；档案、策略与工作流节点沉淀团队约定。
- **确定性装配两端可用：** 组装、导出与断言无需推理；第二模型对比与实时运行需要桌面版。

### 设置与模型管理

- **外观：** 跟随系统 / 浅色 / 深色主题，12 种界面语言（阿拉伯语为 RTL 布局）。
- **AI 与模型（桌面版）：** 本地模型目录与推荐、下载与取消、存储目录选择、默认模型设定；推理使用随附 llama.cpp 运行时。
- **服务商（桌面版）：** BYOK 添加 OpenAI、DeepSeek、Anthropic、Gemini 或 OpenAI 兼容端点，密钥进入系统凭据库。
- **隐私：** 网络总开关与数据边界说明。
- **存储：** 工作区备份导出 / 导入、缓存清理。
- **关于与更新：** 版本、发行说明、更新渠道（stable/beta）与手动检查。

<!-- topic:showcase -->

## 产品一览

以下截图来自已发行的 v3.5.0 工作台实测（Web 构建；桌面应用使用同一套界面）。

| AI 写作 | 指令工坊 |
| --- | --- |
| ![AI Writing 工作区：校对、润色、压缩、扩写与改写工具并列](assets/screenshots/current/v3-ai-writing.png) | ![指令工坊中的任务、结构化区块和已保存版本](assets/screenshots/current/v3-prompt-studio.png) |

| 模型管理 | 文本清理（深色主题） |
| --- | --- |
| ![模型管理：本地模型下载与服务商配置](assets/screenshots/current/v3-model-settings.png) | ![深色主题下的文本清理工作区](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>更多视图：格式转换、设置、移动端、阿拉伯语 RTL</summary>

![格式转换工作区：源文件与文档预览](assets/screenshots/current/v3-conversion.png)

![设置工作区：外观与语言选项](assets/screenshots/current/v3-settings.png)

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
| 多文件处理 | 文件队列 | 一次一个文件 |
| 单文件大小限制 | 取决于系统资源 | 20 MiB |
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
| 更新检查与渠道 | 支持 | 由维护者部署 |
| 语言与主题 | 12 种；浅色、深色、跟随系统 | 12 种；浅色、深色、跟随系统 |

网页版是静态应用：其 Worker 在浏览器内处理所选文件，清理与转换流程不上传内容，但加载托管页面本身仍会访问其宿主，且不保证可离线运行。单文件的临时任务选网页版；文件队列、传统 `.doc`、更高保真的 Word 处理、模型与推理请选桌面版。

<!-- topic:download -->

## 下载与安装

[v3.5.0 发行版](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0)只提供标准安装器：

| 平台 | 发行资产 | 安装方式 |
| --- | --- | --- |
| Windows x64 | `CleanText-Studio-v3.5.0-Windows-x64-Setup.exe` | 运行安装程序，可选择仅当前用户或全部用户；在 Windows 设置中卸载 |
| macOS Apple Silicon（arm64） | `CleanText-Studio-v3.5.0-macOS-arm64.dmg` | 打开 DMG，将应用拖入“应用程序”；删除即卸载 |
| Linux x86_64（Ubuntu 24.04） | `CleanText-Studio-v3.5.0-Linux-x86_64.deb` | `sudo apt install ./CleanText-Studio-v3.5.0-Linux-x86_64.deb`；用包管理器卸载 |
| 离线 Web 归档 | `CleanText-Studio-v3.5.0-Web.zip` | 解压后在本地静态托管 |

自 v3.0.0 起，桌面发行不再提供便携 ZIP、macOS ZIP 与 Linux tar.gz 包；历史版本保留在[发行历史](https://github.com/SiriZhao/CleanText-Studio/releases)中。每个包都内含 `BUILD_MANIFEST.json`，记录确切源码提交与标签。

Windows 安装包未签名；macOS 包为 ad-hoc 签名且未公证，系统可能弹出安全警告。请确认下载来自官方发行页并核验校验和，不要为此关闭系统防护。首次启动时，仅在计划下载模型或使用云端服务商时允许应用联网。

请使用同批发行的 `SHA256SUMS.txt` 校验完整性。Windows PowerShell 示例：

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

### 用 AI 写作校对

在**AI 写作**中选中文字，打开*处理选区*，选择**校对**并执行**生成**。桌面版配好模型后，请求预览会先展示发送内容；确认后在 Diff 视图审阅，只应用你接受的部分。

### 在指令工坊构建 Prompt

选一个模板（例如编码类的*修复缺陷*），填写目标与变量，附加相关代码区间，对照预算检查 Token 估算，运行静态审查，然后导出装配好的 Prompt。随迭代保存版本。

### 准备 Agent 工作流上下文

在格式转换中使用**面向 AI 代理的 Markdown**（Agent-ready）预设重排编号步骤，同时保留代码围栏、路径与指令，再把结果粘贴给你的编码 Agent。该预设是确定性的，不调用也不控制任何 Agent。

### 配置模型（桌面版）

打开**设置与关于 → AI 与模型**下载本地 Qwen3.5 模型（附带硬件推荐），或在**服务商**中添加自己的 OpenAI、DeepSeek、Anthropic、Gemini 或 OpenAI 兼容 Key。网络总开关同时约束两者。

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
| 本地模型用户 | 文本不外发也能校对 | 桌面版下载 Qwen3.5，网络开关保持关闭 |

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

普通的动作列表会保持为列表。对 `$x^2 + y^2 = z^2$` 这类受支持的公式，桌面版 DOCX 路径可导出可编辑的 Word 公式；网页版则以文本表示公式。

在指令工坊中，一个*修复缺陷*模板会从你的变量装配目标、流程、要求与验收标准，附上选定的代码区间，对照预算给出 Token 估算，并在交付前运行 `contains:复现步骤` 之类的断言。

<!-- topic:privacy -->

## 隐私与本地优先

- **默认在你的设备上运行：** 清理、结构化预览、转换、确定性 Prompt 装配、静态审查与导出都不需要账号、密钥或网络。
- **浏览器把文件留在浏览器：** 网页版 Worker 在本地处理所选文件，流程不上传内容；但加载托管页面仍会联系其宿主。
- **联网是显式选择：** 桌面版网络总开关同时管住模型下载与所有云端请求。服务商请求会先展示选中文本、服务商、模型与体量，确认后才发送。
- **密钥留在系统：** API 密钥写入操作系统凭据库（受支持时），或仅存于当前会话，绝不落入设置 JSON。
- **云端服务商留存什么** 取决于其条款与隐私政策；敏感内容扫描尽力而为，发送前请自行复核文本。
- **本地模型**在你的机器上完成推理；模型权重单独下载、以固定 SHA-256 校验，并遵循各自的 Apache-2.0 条款。
- **数据都在本地：** 桌面版工作区数据存于应用存储（已验证跨重装保留），网页版数据存于当前浏览器。无遥测，也没有 CleanText Studio 账号。

延伸阅读：[隐私说明](docs/PRIVACY.md)、[AI 数据处理](docs/AI_PRIVACY.md)、[API 配置](docs/API_CONFIGURATION.md)。

<!-- topic:architecture -->

## 架构

一套 React 工作台界面同时运行在两种外壳里。桌面版将其嵌入 Tauri 2，经由 Rust 宿主与 JSON Lines sidecar 调用 Python 引擎；网页版在 TypeScript Worker 中完成清理与受支持的转换。

```mermaid
flowchart LR
    UI[React 工作台界面<br/>TypeScript + Vite] --> SHELL{运行外壳}
    SHELL -->|桌面版| TAURI[Tauri 2 Rust 宿主]
    TAURI -->|JSON Lines| SIDECAR[Python 3.12 sidecar<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|网页版| WORKERS[Web Worker<br/>浏览器内清理与转换]
    SIDECAR --> MODELS[本地模型 llama.cpp<br/>GGUF + 固定 SHA-256]
    SIDECAR --> CLOUD[BYOK 服务商<br/>OpenAI · DeepSeek · Anthropic · Gemini · 兼容端点]
```

```text
web/src/                 React 界面、TypeScript Worker、本地化
web/src-tauri/           Rust/Tauri 2 桌面宿主
web/src-tauri/python/    与 Python sidecar 的 JSON Lines 桥接
src/cleantext_studio/    Python 引擎：cleaners、document、math、intelligence、llm
evaluation/              指令工坊确定性评测用例
```

旧的 PySide6 桌面应用（`python -m cleantext_studio.main`）是 v2.x 的历史实现，仅保留用于核心回归覆盖，不是 v3.5.0 桌面产品的入口。

<!-- topic:quality -->

## 质量与工程

[v3.5.0 · GitHub Actions](https://github.com/SiriZhao/CleanText-Studio/actions/workflows/release.yml)

- Python 3.12 · pytest · Vitest (77) · Playwright (Chromium, Firefox, WebKit, Mobile WebKit)
- 指令工坊确定性评测：152/152 通过（`evaluation/intelligence_cases.json`）。它度量的是规则行为，不是真实模型的输出质量。
- 十二份翻译目录共 929 个键；界面语言一致性、用户可见字符串审计、冻结清洗行为与依赖安全审查全部在 CI 中执行。
- 发行门禁：三平台原生安装验收（安装、启动、升级、卸载）、Release Manifest、SHA256SUMS、SBOM 与构建溯源。

<!-- topic:faq -->

## 常见问题

**一定要准备模型或 API Key 吗？**

不需要。清理、转换、预览与导出都是本地确定性流程；只有 AI 推理才需要本地模型或你的云端 Key。

**网页版会上传我的文档吗？**

不会上传文档内容，处理在浏览器 Worker 内完成。但打开托管页面这一行为仍会联系 GitHub Pages 宿主，需要完全离线请使用桌面版或下载 Web 归档自行托管。

**网页版和桌面版的转换一样吗？**

同为结构化解析，保真度不同。桌面版可保留受支持的结构并把识别出的公式导出为可编辑 Word 公式；网页版可能简化 Word 专有对象，公式只输出文本。二进制 `.doc` 仅桌面版支持，且需要本地 LibreOffice。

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
4. 开发者可 fork、开分支、补测试并提交 pull request；先读 [CONTRIBUTING.md](CONTRIBUTING.md) 与[开发指南](docs/DEVELOPMENT.md)。

请不要在公开 issue 中附带私密文档、API Key、个人信息或未脱敏日志。安全漏洞请通过 [SECURITY.md](SECURITY.md) 私下报告。一颗 [GitHub star](https://github.com/SiriZhao/CleanText-Studio) 能帮更多人找到这个项目。

<!-- topic:developer -->

## 开发者

正式发行的桌面应用是 Tauri 2（Rust）承载 React/TypeScript 工作台，并以 JSON Lines 挂接 Python 3.12 sidecar。CI 固定 Node.js 24.14.0 与 Rust stable。

Web 开发，位于 `web/`：

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # Vite 开发服务器（web 模式）
npm run typecheck && npm test && npm run build
npm run e2e        # Playwright，Chromium/Firefox/WebKit
```

桌面开发，先在仓库根目录，再进入 `web/`：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
cd web
python src-tauri/build_sidecar.py   # 构建当前平台的原生 sidecar
npm run tauri:dev                    # 运行桌面应用
npm run tauri:build                  # 打包安装器
```

Windows 桌面构建依赖 WebView2 与 MSVC，安装器需要 Inno Setup。核心检查是 `ruff check .`、`mypy src` 与 `python -m pytest`；CI 另有人工智能本地化、冻结清洗、转换回归、依赖安全与各平台打包门禁。历史 PySide6 应用（`python -m cleantext_studio.main`）仅用于核心回归，不是 v3.5.0 产品入口。

<!-- topic:limitations -->

## 已知限制

- 结构化转换不保证无损或像素级往返，请复核诊断并在目标应用中打开重要导出。
- 网页版一次处理一个文件，上限 20 MiB，不支持 `.doc`、模型管理与推理。
- 网页版 DOCX 导入可能简化 Word 专有对象；公式输出为文本而非可编辑 OMML。
- 桌面版 `.doc` 转换依赖本地安装的 LibreOffice。
- 只有受支持的公式能解析为可编辑 Word 公式，畸形或不受支持的表达式需要人工复核。
- 本地推理仅覆盖随附 llama.cpp 运行时管理的 Qwen3.5-2B/4B GGUF 模型，不托管其他模型文件。
- 云端请求受你的服务商可用性、条款与计费影响。
- Windows 安装包未签名；macOS 包为 ad-hoc 签名且未公证。
- 指令工坊的确定性评测度量规则行为，不代表真实模型输出质量。

<!-- topic:license -->

## 项目信息

CleanText Studio 以 [MIT 许可证](LICENSE)分发。项目沿革见[更新日志](CHANGELOG.md)，漏洞报告见[安全政策](SECURITY.md)，依赖署名见[第三方许可证](THIRD_PARTY_LICENSES.md)与[声明文件](THIRD_PARTY_NOTICES.md)，构建产物见 [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases)。模型权重为 Apache-2.0 许可并单独下载。维护者：SiriZhao。欢迎提交聚焦的缺陷报告、文档改进与本地化贡献。
