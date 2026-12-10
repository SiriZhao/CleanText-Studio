<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio 标志"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>让文档清晰起来，方便继续使用。</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">MIT 许可证</a> · Tauri 2 · React · Rust · Python sidecar · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">立即在线试用</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">下载桌面版</a> · <a href="docs/USER_GUIDE.md">用户指南</a></p>

<!-- release:begin -->
**CleanText Studio 3.0.0** · [v3.0.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) · [最新发行版](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![CleanText Studio 文本清理工作区](assets/screenshots/current/v3-cleanup-light.png)

CleanText Studio 是一款开源文本与文档工作台，可将复制来的内容和日常文档整理为清晰、有结构的 Markdown、TXT 和 Word 文件。清理文本、转换格式、预览结果，并检查文档结构。桌面版适合批量处理及更完整的 Word 文档工作流；Web 版无需安装，可在浏览器中完成单文件处理。

[**立即在线试用**](https://sirizhao.github.io/CleanText-Studio/) · [**下载桌面版**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [阅读用户指南](docs/USER_GUIDE.md)

如果它为你的学习、工作或开发带来了便利，欢迎在 [GitHub 上点亮 Star](https://github.com/SiriZhao/CleanText-Studio)，让更多人发现这个项目。

<!-- topic:toc -->
## 本页导航

[为什么使用](#为什么使用-cleantext-studio) · [主要功能](#主要功能) · [桌面版与 Web 版](#桌面版与-web-版) · [五分钟上手](#五分钟上手) · [适用人群](#适用人群) · [格式支持](#格式支持矩阵) · [效果示例](#可复现的效果示例) · [技术架构](#技术架构概览) · [隐私](#隐私与数据控制) · [常见问题](#常见问题) · [参与贡献](#参与贡献)

<!-- topic:why -->
## 为什么使用 CleanText Studio

从网页、聊天工具或 AI 助手复制文字时，常会带上断裂的换行、多余的 Markdown 符号和不一致的列表。Word 文档里的标题、表格单元格和公式也不只是普通字符：简单的查找替换很难判断哪些结构有用、哪些只是格式残留。

CleanText Studio 将清理和格式转换放在一个可检查的工作区中。你可以预览文档结构、查看转换诊断，再决定是否导出。Markdown 是一种带有轻量标记的纯文本格式，可表达标题、列表、链接、代码和表格；DOCX 是 Word 的可编辑文档格式。两者之间转换，有助于继续编辑、分享，或为 AI 工作流整理上下文。

Web 版可直接试用，无需安装桌面软件；两个版本都不要求注册 CleanText Studio 账号。项目采用 MIT 许可证。基础文本清理和文档转换不需要 AI 服务、API Key 或向模型服务商付费。

<!-- topic:features -->
## 主要功能

- **文本清理：** 按需处理 Markdown 标记、段落换行、URL 和拆散的操作标签。清理后可对照原文检查，再复制或导出。
- **保留文档结构：** 将标题、段落、列表、链接、代码、表格和受支持的公式作为文档内容处理，而不是一概删除符号。
- **常用格式互转：** 支持导入和导出 Markdown、TXT 与 DOCX。转换诊断会提示可能需要复核的内容。
- **表格与公式：** 桌面版可处理原生 Word 表格、受支持的合并单元格，以及可识别的 LaTeX 风格或 Word OMML 公式。受支持的公式可导出为可编辑的 Word 公式，但这不等于完整支持 LaTeX。
- **Agent-ready Markdown：** 确定性预设可整理可识别的步骤和列表，并保留围栏代码、路径和指令。它不会调用、控制或官方集成 Codex、Claude Code 等 Agent。
- **可选 AI 优化：** 桌面版可由用户配置服务商和自己的密钥；查看所选文本与请求信息并确认后才会发送。AI 建议需经检查后才会采纳。
- **多语言界面：** 桌面版和 Web 版均支持 12 种语言（含阿拉伯语 RTL），并提供浅色、深色和跟随系统主题。



- **AI 写作与提示词工作室：** v3.0.0 候选版加入桌面端校对、润色、改写和修改审阅工作区，并提供可在桌面端与 Web 使用的提示词编辑。模型设置和推理需要桌面应用；云端服务需要配置你自己的服务商凭据。

<!-- topic:desktop -->
<!-- topic:web -->
## 桌面版与 Web 版

| 能力 | 桌面版 | Web 版 |
| --- | --- | --- |
| Markdown、TXT、DOCX 输入与输出 | 支持 | 支持 |
| 旧式二进制 `.doc` | 支持，需本机安装 LibreOffice | 不支持 |
| 多文件处理 | 文件队列 | 一次处理一个文件 |
| 单文件大小限制 | 取决于系统可用资源 | 20 MiB |
| Word 表格与合并单元格 | 原生表格及受支持的合并结构 | 导入结构可能被规范化 |
| Word 公式 | 受支持的 OMML 可保留为可编辑公式 | 公式以文本形式表示 |
| 可选 AI 优化 | 支持自带服务商配置 | 不提供 |
| 语言与主题 | 12 种；浅色、深色、跟随系统 | 12 种；浅色、深色、跟随系统 |

Web 版是静态浏览器应用，使用 Web Worker 在浏览器本地处理所选文件；清理和转换流程不会上传文件内容。访问托管网页仍会向站点托管服务发送常规请求，也不保证离线可用。临时处理、单文件任务可先用 Web 版；需要队列、旧式 `.doc`、更完整的 Word 结构处理或可选 AI 优化时，选择桌面版。

![CleanText Studio 文档转换工作区](assets/screenshots/current/desktop-conversion.png)

<!-- topic:getting-started -->
## 五分钟上手

### 在线试用

1. 打开 [CleanText Studio Web 工作台](https://sirizhao.github.io/CleanText-Studio/)，无需账号或 API Key。
2. 在侧边栏选择 **Text Cleaning**（文本清理）或 **Document Conversion**（文档转换）。
3. 将文字粘贴到来源区域，或选择 **Open file**（打开文件），导入不超过 20 MiB 的 Markdown、TXT 或 DOCX。
4. 转换时选择目标格式，并按需选择 **Agent-ready Markdown** 等预设。
5. 点击 **Clean text**（清理文本）或 **Convert**（转换），检查预览与诊断信息，再点击 **Copy**（复制）或 **Download**（下载）。

粗体英文为当前英文界面的实际标签，软件也提供其他语言界面。Web 版不支持二进制 `.doc`、批量处理或 AI 优化；部分 Word 专有对象可能被简化，公式会以文本形式导出。详见[格式转换指南](docs/DOCUMENT_CONVERSION.md)。

### 教程一：清理从 AI 工具复制的文本

进入 **Text Cleaning**，粘贴草稿，按文本来源选择清理选项并运行。用文本视图或文档预览对照原文和结果，检查标题、列表、链接及公式，再复制或导出为 Markdown、TXT 或 DOCX。确认导出内容无误前，请保留原始文档。

### 教程二：将 Markdown 转成可编辑的 Word 文件

进入 **Document Conversion**，打开 `.md` 文件，将目标格式设为 DOCX，并选择适合源文档的结构预设。转换后查看预览、诊断、表格和公式，再下载文件并用 Word 或其他 DOCX 编辑器检查。转换不保证分页和版式完全一致。

### 教程三：准备供 Agent 工作流使用的 Markdown

在桌面版 **Document Conversion** 中打开 TXT 或 DOCX，选择 Markdown 输出及 **Agent-ready Markdown** 预设。导出前检查标题、步骤、列表、代码块、路径和诊断信息，再将 Markdown 放入你使用的 Agent 的上下文或任务说明中。CleanText Studio 负责整理文档，Agent 仍由你单独运行。

<!-- topic:download -->
## 下载与安装

请从 [最新 GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) 下载：

- **Windows x64：** `CleanText-Studio-v3.0.0-Windows-x64-Setup.exe`，用于标准安装的 Inno Setup 安装程序。
- **macOS Apple Silicon（arm64）：** `CleanText-Studio-v3.0.0-macOS-arm64.dmg`。
- **Linux x86_64（Ubuntu 24.04）：** `CleanText-Studio-v3.0.0-Linux-x86_64.deb`。
- **Web：** `CleanText-Studio-v3.0.0-Web.zip`，Web 工作台的离线副本；不保证完全离线运行。

自 v3.0.0 起，桌面发行仅提供标准安装包，不再提供便携 ZIP、macOS ZIP 或 Linux tar.gz；旧版便携包与归档仍可在发行历史中获取。每个安装包都附带 `BUILD_MANIFEST.json`，标明精确的源码提交与标签。

Windows 包未签名；macOS 包未签名且未经公证，系统可能显示安全提醒。请确认来源为官方 Release 并核对校验值，不要关闭系统安全保护。Windows 安装版可从系统设置卸载；便携版删除解压目录即可。macOS 解压后按系统的正常安全流程操作。Linux 若提示缺少系统库，请查看 Release 说明。

下载同一发行页面中的 `SHA256SUMS.txt`，将其校验值与安装包计算结果比较。Windows PowerShell 示例：

```powershell
Get-FileHash .\CleanText-Studio-v3.0.0-Windows-x64-Setup.exe -Algorithm SHA256
```

哈希校验用于确认文件与发布校验值一致，并不代表代码签名。更多信息见[构建与发行指南](docs/RELEASE.md)。

<!-- topic:privacy -->
## 隐私与数据控制

基础文本清理、预览和文档转换均在本地运行。Web Worker 在浏览器中处理选中的文件；清理和转换流程不会上传文件内容。访问在线工作台仍需向托管站点发出常规网页请求，且不承诺离线可用。

AI 优化是桌面版可选功能。用户配置服务商、选中文本、查看请求并确认后，所选文本才会发送给配置的服务。对方如何保留或使用数据，以其自身政策为准。支持的平台会将 API Key 存入操作系统凭据库；也可以只保留在当前会话，不写入普通设置 JSON。敏感信息扫描只是尽力检查，并非安全保证。发送前请核对文本及服务商。

参阅[隐私说明](docs/PRIVACY.md)、[AI 数据处理](docs/AI_PRIVACY.md)、[API 配置](docs/API_CONFIGURATION.md)和[安全政策](SECURITY.md)。

<!-- topic:scenarios -->
## 适用人群

| 使用者 | 常见任务 | 建议操作 |
| --- | --- | --- |
| 普通电脑用户 | 清理网页或聊天中复制来的断行文字 | 粘贴文本、检查预览，再复制或下载 |
| 学生 | 整理课堂笔记和复习资料 | 保留标题与列表，导出可继续编辑的 DOCX |
| 科研人员 | 将受支持的公式和表格放入 Word | 使用桌面版转换，并检查公式及表格诊断 |
| 办公人员 | 整理会议记录、报告和工作文档 | 打开 TXT、Markdown 或 DOCX，检查后导出 |
| 写作者 | 在常见文档格式间整理草稿 | 对照结构预览后再分享 |
| AI 工具使用者 | 准备任务说明和项目上下文 | 导出 Agent-ready Markdown，并检查代码与路径 |
| 开发者 | 整理规格说明和仓库文档 | 保持标题、链接、列表和代码块清晰可读 |

<!-- topic:conversion -->
## 格式支持矩阵

下表列出可用的来源格式与目标格式。二进制 `.doc` 是较旧的 Word 格式，并非 DOCX 的另一种叫法。

| 来源 | 桌面版目标格式 | Web 版目标格式 | 说明 |
| --- | --- | --- | --- |
| Markdown | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 可解析并预览文档结构 |
| TXT | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 结构识别受内容和预设影响 |
| DOCX | Markdown、TXT、DOCX | Markdown、TXT、DOCX | Web 版可能简化 Word 专有对象 |
| 二进制 `.doc` | Markdown、TXT、DOCX，需本机 LibreOffice | 不支持 | 需另行安装 LibreOffice |

桌面转换使用结构化文档树处理受支持内容，可保留原生表格、部分合并单元格及可识别的公式。页眉页脚、文本框、批注、域、脚注、图片、复杂表格布局或不受支持的公式可能无法完整往返；Markdown 本身也无法表达所有 Word 版式。请查看诊断，并在目标编辑器中打开重要文件。格式转换不保证无损或像素级一致。更多边界见[转换指南](docs/DOCUMENT_CONVERSION.md)。

<!-- topic:examples -->
## 可复现的效果示例

Agent-ready Markdown 预设可按规则识别常见编号步骤并整理结构；它不会让模型改写内容。

**输入文本**

```text
1. 项目目标
说明受众和范围。
2. 约束条件
保持源文件不变。
```

**桌面转换器的实际输出**

```markdown
# 项目目标
说明受众和范围。
## 约束条件
保持源文件不变。
```

预设也会保留普通操作列表的内容：

```text
- 检查来源
- 查看警告
- 导出结果
```
此列表在 Markdown 中仍保持原样，不会改写成标题，也不会交由模型重写。

对于 `$x^2 + y^2 = z^2$` 这类受支持的公式，桌面 DOCX 流程可能将其导出为可编辑的 Word 公式。请以转换诊断和实际输出为准；这不代表完整支持 LaTeX，Web 版会将公式表示为文本。

<!-- topic:architecture -->

## 技术架构概览

桌面端使用 Tauri 2、React 和 TypeScript 构建界面，由 Rust 宿主连接版本化 JSON Lines Python sidecar，提供文档处理和模型能力。Web 端是静态 React/Vite 应用，使用 TypeScript Web Worker 在浏览器本地执行文本清理与支持的格式转换。提示词编辑可在 Web 使用，模型设置和推理仅在桌面端提供。

```text
web/src/                 React UI, TypeScript workers, localization
web/src-tauri/           Rust/Tauri desktop host
web/src-tauri/python/    JSON Lines bridge to the Python sidecar
src/cleantext_studio/    Python document and intelligence modules
```

<!-- topic:limitations -->
## 已知限制

- 结构化转换不保证无损，也不保证版式像素级一致。
- Web 版一次处理一个文件，单文件上限 20 MiB；不支持 `.doc` 和 AI 优化。
- Web 版导入 DOCX 时可能简化 Word 专有对象；公式导出为文本，不是可编辑 OMML 公式。
- 桌面版转换二进制 `.doc` 需要本机安装 LibreOffice。
- 只有受支持的公式可被解析并导出为可编辑的 Word 公式；异常或不支持的公式需要人工检查。
- 某些文档对象可能被简化或省略；请查看诊断，并在目标应用中检查重要结果。
- 可选 AI 优化需要用户自行配置服务，可能产生服务商费用；项目不提供公共 API Key。

<!-- topic:faq -->
## 常见问题

**CleanText Studio 免费吗？需要注册吗？**

项目采用 MIT 许可证。使用 Web 工作台或桌面版无需注册 CleanText Studio 账号。

**一定要使用 AI 或填写 API Key 吗？**

不需要。基础清理和转换均可独立使用。只有主动启用桌面 AI 优化时，才需要配置自己的服务。

**我的文件会被上传吗？**

清理和转换流程在本地执行，Web 版也由浏览器 Worker 处理。如果你确认 AI 优化请求，所选文本会发送给配置的服务商。

**支持 Word 文件和公式吗？**

桌面版和 Web 版都支持 DOCX，但保真能力不同。桌面版可保留受支持的结构，并将可识别公式导出为可编辑的 Word 公式；Web 版可能简化 Word 对象，公式以文本表示。二进制 `.doc` 需桌面版和本机 LibreOffice。

**为什么导出的 Word 版式变了？**

Word 中有些布局和对象无法由 Markdown 或浏览器转换器表达。请查看诊断与[格式说明](docs/DOCUMENT_CONVERSION.md)，并用 DOCX 编辑器检查导出文件。

**为什么系统提示安装包有风险？**

当前 Windows 包未签名，macOS 包未签名且未经公证。请从官方 Release 下载并核对校验值，遵循系统提示，不要关闭安全保护。

**如何切换语言和主题？**

打开 **Settings**，选择界面语言或 **Light**、**Dark**、**System**。两个客户端均支持 12 种语言及这三种主题选项。

<!-- topic:contribute -->
## 参与贡献

不写代码也能帮助项目。你可以试用并分享实际场景、报告可复现的问题，或指出不自然的翻译。完善文档和本地化同样有价值。

1. 先查看[现有 Issues](https://github.com/SiriZhao/CleanText-Studio/issues) 和 Pull Requests；较大的改动请先讨论。
2. 提交 Bug 时，请在[问题报告](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml)中写明软件版本、操作系统、复现步骤、预期结果和实际结果。
3. 开发者可 Fork 仓库，创建聚焦的分支，补充或更新测试，再提交 Pull Request。
4. 开始前请阅读[贡献指南](CONTRIBUTING.md)、[开发指南](docs/DEVELOPMENT.md)和[翻译指南](docs/TRANSLATION_GUIDE.md)。

请勿在公开 Issue 中上传私人文件、API Key、个人信息或未脱敏日志。安全漏洞请通过 [SECURITY.md](SECURITY.md) 私下报告。如果项目对你有帮助，欢迎在 [GitHub 点亮 Star](https://github.com/SiriZhao/CleanText-Studio)，帮助更多人找到它。

<!-- topic:developer -->
## 开发者入口

桌面端使用 Python 3.12 和 PySide6；静态 Web 端使用 TypeScript、Vite 与浏览器 Web Worker，CI 固定使用 Node.js 24.14.0。可从[开发指南](docs/DEVELOPMENT.md)、[架构说明](docs/ARCHITECTURE.md)、[文档转换说明](docs/DOCUMENT_CONVERSION.md)和[贡献指南](CONTRIBUTING.md)开始。

Windows 下创建环境并运行桌面程序：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

在仓库根目录启动 Web 开发服务器：

```sh
cd web
npm ci
npm run dev
```

主要检查命令为 `ruff check .`、`mypy src` 和 `python -m pytest`。在 `web/` 中运行 `npm test`、`npm run build` 和 `npm run e2e`。CI 还会检查本地化、冻结的清理行为、格式转换回归、依赖安全和支持平台的打包。具体矩阵和门槛以工作流为准；本机通过不代表已在其他操作系统验证。

<!-- topic:license -->
## 项目信息

CleanText Studio 采用 [MIT 许可证](LICENSE)。项目历史见[更新日志](CHANGELOG.md)，漏洞报告方式见[安全政策](SECURITY.md)，依赖归属见[第三方许可证](THIRD_PARTY_LICENSES.md)和[第三方声明](THIRD_PARTY_NOTICES.md)，已发布的软件包见 [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases)。维护者：SiriZhao。欢迎提交聚焦的问题报告、文档改进和本地化贡献。
