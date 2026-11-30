<p align="center">
  <img src="assets/icon.png" width="96" alt="CleanText Studio logo">
</p>

<h1 align="center">CleanText Studio</h1>

> **CleanText Studio v2.5.5 正式版** · [在线使用 Web 工作台](https://sirizhao.github.io/CleanText-Studio/) · [下载桌面安装包](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [本地运行说明](web/README.md)
>
> CleanText Studio 是面向人类与 AI Agent 的开源文档与 Markdown 工作台。文本清洗用于去除排版残留，文档转换用于保留 Markdown、TXT、DOCX 及通过桌面版 LibreOffice 转换的真实二进制 DOC 文档结构。


<p align="center"><strong>将杂乱的人工智能生成和复制的文本转换为干净、结构化、专业的文档。</strong></p>

<p align="center">
  Windows、macOS、Linux 的隐私优先、本地优先的 AI 文本清理和文档格式化应用程序。
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.ru.md">Русский</a> · <a href="README.ar.md">العربية</a> · <a href="README.hi.md">हिन्दी</a>
</p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases"><img src="https://img.shields.io/github/v/tag/SiriZhao/CleanText-Studio?label=release&sort=semver" alt="Latest tag"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB" alt="Python 3.12">
  <img src="https://img.shields.io/badge/Windows-x64-0078D4" alt="Windows x64">
  <img src="https://img.shields.io/badge/macOS-Apple%20Silicon-000000" alt="macOS Apple Silicon">
  <img src="https://img.shields.io/badge/Linux-x86_64-FCC624" alt="Linux x86_64">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2ea44f" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/open%20source-community%20welcome-8250df" alt="Open source">
</p>

<p align="center">
  <a href="#download"><strong>下载 Windows、macOS、Linux</strong></a> ·
  <a href="#quick-start">快速入门</a> ·
  <a href="#contributing">贡献</a>
</p>

<div align="center">
  <img src="assets/screenshots/v2.5.5/locale-main-zh-CN.png" alt="CleanText Studio showing source text, cleanup controls, and a structured result" width="100%">
</div>

桌面端可从侧栏切换文本清理和格式转换，当前文档及结果会保留。「设置」中可调整界面语言和主题，两者默认跟随系统，也会保存手动选择。Web 端支持与桌面端相同的 12 种界面语言，并可下载 UTF-8 TXT、Word DOCX 或结构化 Markdown。文件只在浏览器内处理。Web 转换可能简化 Word 专用对象，公式保留为文本。

>  [v2.5.5 ? ????](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5).**正式版本：** v2.5.5 · **桌面版下载：** [GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · **Web 工作台：** [在线使用](https://sirizhao.github.io/CleanText-Studio/)

CleanText Studio 有助于将复制的页面、笔记和人工智能辅助草稿转换为可编辑文档，而无需扁平化其有用结构。它会清理演示文稿残留物，恢复标题、列表、表格和支持的数学表达式，然后导出经过修饰的 DOCX 或 UTF-8 TXT 文件。

- **保持结构：** 恢复标题、引文、列表、表格、链接和段落，而不是将文档视为字符流。
- **保持公式可编辑：** 检测支持的 LaTeX，导入支持的 Word OMML，并发出本机 Word OMML 方程。
- **保持 DOCX 结构原生：** 通过规范树打开 Word 文档，保留合并的表格单元格，并在不将源扁平化回文本的情况下进行清理。
- **保持本地控制：** 设备上的基本清理、预览和导出工作；可选的人工智能细化是由用户明确发起的。
- **保持循环查看：** 在导出之前检查文本模式或预览模式。

### v2.5.0 文档转换

v2.5.0 正式版将文本清理与保留结构的文档转换分开。Agent-ready Markdown 预设保留指令、代码块和路径，不改写内容，也不将内容发送到 AI 服务。Web 工作台在浏览器本地处理最大 20 MiB 的 Markdown、TXT 和 DOCX 文件，可[在线使用](https://sirizhao.github.io/CleanText-Studio/)或查看[本地运行说明](web/README.md)。二进制 DOC、完整清理及支持的 OMML 仍为桌面版功能。请参阅[转换矩阵](docs/DOCUMENT_CONVERSION.md)。

## ✨ 特点

### AI 文本清理确保文档质量

CleanText Studio 是一款提高写作效率和文档格式设置的工具。它可以从复制的文本和人工智能辅助的文本中删除不必要的格式残留，同时保留含义。其目的是文档质量、结构恢复和导出。

- 删除 Markdown 标记、强调残留、水平线、复制的 HTML 片段、装饰性表情符号和碎片说明标签。
- 使用紧凑、智能部分或保留所有换行模式恢​​复自然段落。
- 选择如何保留显示文本、链接和独立 URL。

### Markdown 清理

删除仅表示的 Markdown，同时保留文档所需的内容：标题、强调含义、链接、代码和表格可以独立处理，而不是通过破坏性的全局替换来处理。

### 段落细化

选择简短的源代码包装是否应成为紧凑的散文，在有意义的边界上保持分隔，或保留每个段落分隔符以供编辑审查。

## 文档结构恢复引擎

v2.1.0 将受保护的清理输出转换为一种类型的 `DocumentTree`。
文本模式、文档预览、结构报告和 DOCX 导出消耗
同一棵树，因此表格和公式不会被每个独立地重新检测
输出路径。- 标题和层次结构
- 有序和无序列表
- 引号和代码块
- Markdown 表和已清理的单元格
- 段落、链接和源感知内联运行
- 稳定的节点 ID、源范围、验证警告和显式回退元数据

对于本机 DOCX 输入，源适配器读取段落、列表、超链接、
表格、合并单元格、公式和正文顺序直接放入规范中
树。未编辑的 DOCX 文本在清理过程中保持结构感知；编辑
文本投影使源树无效并切换回正常状态
文本恢复路径。 Word OMML 导入到使用的相同公式 AST 中
预览和 DOCX 导出，因此支持的方程可以往返
`Formula AST -> OMML -> Formula AST` 而不被视为纯文本。

合并表用行跨度、列跨度、合并锚点和
规范 AST 和预览中的延续单元。 DOCX `w:gridSpan` 和
`w:vMerge`，加上 HTML `rowspan` 和 `colspan`，映射到该共享模型，并且是
在 Word 导出期间恢复。

复杂的回归夹具包含 33 个标题、20 个 Markdown 表、160 个
数据行、1,221 个表格单元格（包括标题）和 39 个公式节点。的
v2.1.0 奇偶校验门验证相同的 20 个表、180 个表行、1,221 个单元格和
生成的 DOCX 中有 39 个可编辑的 OMML 方程，支持零 LaTeX
残留物。不受支持或格式错误的自定义表达式仍然可以审查，并且可以
报告； CleanText Studio 未声明完整的 LaTeX 覆盖范围。

### 标题和列表

使用保存或归化模式来保留有用的层次结构，而不会将意外的 Markdown 标记带入专业文档中。

### 表格和引文

Markdown 表格单元格获得与普通散文相同的清理保护，并且引用/代码块保持不同的块，而不是合并到周围的文本中。

v2.1.0 添加了规范的合并单元支持。预览使用真实的行/列跨度，
和 DOCX 导出从同一棵树写入水平和垂直合并。
HTML 合并表被接受作为输入并转换为相同的规范
代表。

### 高级公式支持

公式处理是故意结构化的，而不是显示文本替换的集合。

- 检测散文、列表和表格单元格中的 `$...$`、`$$...$$`、`\(...\)`、`\[...]` 和有界裸公式候选。
- 将安全的 LaTeX 子集解析为预览和 DOCX 导出共享的一个 AST。
- 支持分数、索引根、脚本、分隔符、重音、常见样式、希腊符号、函数、积分、总和、乘积、限制和支持的矩阵。
- 将支持的公式导出为可编辑的 Word OMML 而不是可见的 LaTeX 源。
- 将支持的 Word OMML 导入公式 AST，而不是因文本扁平化而丢失本机方程。

**检测边界。**

在普通清理之前，候选配方受到保护。检测器会拒绝明显的 URL、Windows 路径、类似代码的文本和类似货币的美元值，以避免将普通文本转换为方程式。

**公式标准化。**

空格和明显的分隔符问题可以在受保护的公式运行中标准化。内联公式周围的源文本保留普通文本并保留其标点符号。

**Word OMML.**

支持的公式成为本机 Office Math 元素，例如分数、根、脚本、重音符号、分隔符、矩阵和 n 元运算符。它们旨在在 Word 中保持可编辑状态。

**OMML 导入。**当 DOCX 已包含本机 Office Math 时，适配器会保留公式
边界并将支持的结构解析为共享 AST。不支持
OMML 在文本投影中保持可见，并标有警告，并且永远不会
默默地被一个偏方程取代。

### 导出和审核

|能力|你得到什么 |
| --- | --- |
| **DOCX 导出** |原生 Word 标题、列表、表格和支持的可编辑方程。 |
| **TXT 导出** |干净的 UTF-8 文本传递，没有丰富的文档对象。 |
| **Markdown 输入** |清理 Markdown/MD 源，同时保留有意义的结构。 |
| **文本和预览模式** |导出前查看规范化文本或面向文档的预览。 |

### DOCX 导出

当收件人需要包含标题、列表、本机表格和支持的方程的可编辑文档时，请使用 DOCX。导出器报告结构限制，而不是默默地压平已识别的对象。

### TXT 导出

使用 TXT 进行便携式 UTF-8 切换。它保留规范化的文本语义，但故意无法对本机 Word 表或 OMML 对象进行编码。

**交付前预览。**

预览模式渲染导出时使用的相同块和公式模型。它是一个审查界面，而不是一个单独的重写引擎。

### 隐私第一

- 基本清理、预览和 DOCX/TXT 导出在本地执行。
- 文本不会仅仅因为粘贴、清理、预览或导出而被上传。
- AI 增强是可选的，并使用您选择的提供商、端点、模型和 API 密钥。
- API 键永远不会包含在导出的文档配置中。

**本地处理。**

本地清理不需要帐户。该应用程序没有共享公钥，并且不会在普通粘贴、预览、清理或导出过程中上传文档。

**用户拥有的人工智能访问权限。**

当使用人工智能细化时，选定的提供商仅接收用户发起的请求所需的材料。提供商条款和您组织的共享政策仍然适用。

## 截图

<div align="center">
  <img src="assets/screenshots/v2.5.5/web-light.png" alt="Browser workspace in Light appearance" width="48%">
  <img src="assets/screenshots/v2.5.5/desktop-dark.png" alt="Desktop workspace in Dark appearance" width="48%">
  <img src="assets/screenshots/v2.5.5/web-collapsed.png" alt="Browser workspace with collapsed navigation" width="48%">
</div>

<div align="center">
  <img src="assets/screenshots/v2.5.5/desktop-collapsed.png" alt="Desktop preview and collapsed navigation with the rules inspector open" width="48%">
  <img src="assets/screenshots/v2.5.5/web-dark.png" alt="Browser workspace in Dark appearance" width="48%">
  <img src="assets/screenshots/v2.5.5/desktop-conversion.png" alt="Desktop Markdown to DOCX conversion" width="48%">
</div>

<div align="center">
  <img src="assets/screenshots/v2.5.5/desktop-about.png" alt="Desktop About and help" width="48%">
  <img src="assets/screenshots/v2.5.5/web-mobile.png" alt="Mobile browser workspace" width="48%">
  <img src="assets/screenshots/v2.5.5/web-about.png" alt="Browser About and help" width="48%">
</div>

所有屏幕截图均来自真实的 Qt 应用程序，其中包含公共示例内容。它们不包含 API 密钥、私有路径、浏览器窗口或生成的模型。

<a id="download"></a>

## 下载 Windows、macOS、Linux

CleanText Studio v2.5.5 提供 Windows x64、macOS arm64 和 Linux x86_64 软件包。请在 [v2.5.5 GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) 下载文件、查看发行说明并核对 SHA256 校验和。

**[最新版本](https://github.com/SiriZhao/CleanText-Studio/releases/latest)**

|套餐 |最适合 |笔记|
| --- | --- | --- |
| **Windows 安装程序** |日常使用|每用户安装、开始菜单条目和卸载支持。 |
| **便携式 ZIP** |一个独立的文件夹 |先解压，然后运行可执行文件；无需单独安装 Python。 |
| **SHA256SUMS.txt** |下载验证|安装前比较您下载的软件包。 |

> v2.5.5 为正式稳定版。请从 GitHub Release 下载对应平台的软件包，并使用其中的 SHA256SUMS.txt 校验。

### 安装程序

当您需要正常的 Windows 集成、开始菜单条目以及通过 Windows 卸载时，请选择安装程序。

### 便携版当您需要一个独立的文件夹时，请选择便携式 ZIP。将其解压缩到可写位置并将解压缩的文件保存在一起。


已发布的版本文件名：

- `CleanText-Studio-v2.5.5-Windows-x64-Setup.exe`
- `CleanText-Studio-v2.5.5-Windows-x64-Portable.zip`
- `CleanText-Studio-v2.5.5-macOS-arm64.zip`
- `CleanText-Studio-v2.5.5-Linux-x86_64.tar.gz`
- `CleanText-Studio-v2.5.5-Web.zip`
- `CleanText-Studio-v2.5.5-Windows-x64-SBOM.cdx.json`
- `CleanText-Studio-v2.5.5-macOS-arm64-SBOM.cdx.json`
- `CleanText-Studio-v2.5.5-Linux-x86_64-SBOM.cdx.json`
- `CleanText-Studio-v2.5.5-Web-SBOM.cdx.json`
- `SHA256SUMS.txt`

### 验证下载

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-Windows-x64-Setup.exe -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

## 快速开始

1. **粘贴或打开文本。** 添加复制的文本、Markdown、TXT 或支持的文档。
2. **选择清理规则。** 选择预设，然后调整 Markdown、链接、段落、标题/列表、表格和公式选项。
3. **处理和检查。** 单击**清理**，在文本和预览模式之间切换，并检查结果。
4. **导出。** 选择 Word 用于恢复的文档结构，或选择 TXT 用于便携式规范化文本文件。

### 导入文本

直接粘贴到源面板或打开支持的文本/文档输入。使用档案、合同或出版材料时，请保留原始来源。

### 选择规则

从预设开始，然后仅更改当前文档所需的设置。清洁选择是稳定值而不是翻译标签。

### 查看输出

使用文本模式检查规范化文本，使用预览模式在提交导出之前检查标题、列表、表格和公式。

## 一个简短的前后示例

**输入**

```markdown
### **Research notes** ✨
---

Read the **draft** first.

- Keep the main conclusion
- Remove decorative labels

| Item | Value |
| --- | --- |
| Formula | \( E = mc^2 \) |

https://example.com/reference
```

**结果**

```text
Research notes

Read the draft first.

• Keep the main conclusion
• Remove decorative labels

The table and supported formula remain structured in Preview and DOCX export.
```

## 表格、公式和 Word 导出

Markdown 表成为结构化表块。预览模式显示一个表格，DOCX 导出写入一个带有标题行和内容感知宽度的本机 Word 表。

对于公式，CleanText Studio 会保护支持的数学，同时清理周围的散文。 v2.1.0 特别改进了嵌入散文、列表和表格单元格中的表达式。意见动态回归将 172 个源数学节点映射到 172 个预览和 DOCX 节点，没有删除、重复、移动、失败标记或受支持的原始 LaTeX 节点。

<div align="center">
  <img src="assets/screenshots/v2.5.5/web-conversion.png" alt="Browser conversion result" width="72%">
</div>

### 表工作流程

在预览模式下查看表格标题、单元格和布局。 DOCX 结果是本机表，而不是粘贴的 Markdown 分隔符网格。

### 公式工作流程

将公式保留在文本上下文中。对于支持的语法，将 Word 方程导出为 OMML；对于未知的宏，请在交付前查看整个公式的后备警告。

## 可选的 AI 细化 (BYOK)

AI 细化是可选的。本地清理不需要帐户、网络连接或 API 密钥。当您有意使用 AI 优化时，您需要提供自己的提供程序配置和 API 密钥。 DeepSeek 和已安装配置公开的其他提供程序显示在 AI 设置对话框中；在发送敏感材料之前查看所选提供商的数据条款。

### 提供者配置

提供程序、端点、模型、API 样式和密钥存储在应用程序中配置。技术 ID 独立于本地化显示标签。

### 数据流

该应用程序不运行共享代理API。当您明确请求 AI 优化时，请求仅传输到您配置的提供商端点。

## 本地化和主题

桌面UI支持简体中文、繁体中文、英语、日语、韩语、西班牙语、法语、德语、巴西葡萄牙语、俄语、阿拉伯语和印地语。语言更改在运行时发生并保留源、结果、选择和撤消状态。阿拉伯语使用 RTL 布局，而 URL、代码和技术值仍然可读。

浅色和深色主题共享一个圆形组件系统。该项目不会重新分发 Apple PingFang 字体。

### 语言

检查 12 个官方 UI 目录的关键完整性和运行时文本一致性。欢迎社区对翻译进行审查。

### 主题

浅色和深色调色板使用相同的卡片、焦点、复选框和滚动表面规则，因此视觉层次结构保持一致。

## 系统要求

- Windows / macOS / Linux
- 当前支持的 Windows、macOS 或 Linux 桌面环境
- 发布包没有单独的 Python 运行时
- 互联网仅用于 GitHub 下载、外部链接或您明确提出的 AI 请求

Windows SmartScreen 可以警告新的未签名或低信誉版本。从存储库发布页面下载，验证 SHA256 校验和，并遵循您组织的安装策略。

### 离线使用

安装后本地清理、预览或 DOCX/TXT 导出不需要网络连接。

## 从源代码运行

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\pip install -e ".[dev]"
$env:PYTHONPATH = "src"
.\.venv\Scripts\python -m cleantext_studio.main
```

### 开发环境

使用 Python 3.12 和开发附加功能。该项目的所有平台工具由 CI 在真实的 Windows、macOS 和 Linux 运行器上执行。

## 测试和构建

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\ruff check .
.\.venv\Scripts\mypy src/cleantext_studio
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python scripts/check_translations.py
.\.venv\Scripts\python scripts/audit_user_visible_strings.py
.\.venv\Scripts\pip-audit -r requirements.lock
.\.venv\Scripts\python scripts/verify_cleaning_freeze.py
.\scripts\build_windows.ps1
```

该构建写入可移植和安装程序工件、校验和、SBOM 以及
`dist/` 的发行说明。有意不提交构建输出。

### 质量门

Ruff、mypy、pytest、包覆盖门、翻译检查、
用户可见的字符串审核、依赖性审核、屏幕截图检查以及
清洁防冻装置在本地和 CI 中运行。影响稳定的变化
清理输出必须解释并测试兼容性影响。

## 项目架构

```text
src/cleantext_studio/
├── cleaners/    stable cleanup pipeline and document blocks
├── math/        detection, parsing, preview, and Word OMML rendering
├── exporters/   DOCX and TXT export
├── i18n/        runtime locale service and catalogs
├── ui/          themes, cards, and desktop widgets
└── llm/         optional user-configured AI providers
```

### 表示层

桌面UI、主题系统和i18n服务提供稳定的数据和消息ID。切换语言或主题不应重新运行清理或更改文档状态。

### 核心层

清理器、公式解析、表处理和导出器使用结构化文档块。这种分离可以防止 UI 工作默默地改变内容语义。

## 路线图

### v1.5 — 已完成

- 运行时多语言用户界面
- 配方检测和Word OMML导出
- 原生 Word 表、DOCX 导出和 Windows 打包

### 未来探索

- Linux支持
- macOS 支持
- 插件系统
- 更多可选的AI提供商

路线图项目不是承诺或当前发布的平台。

### 社区优先事项

高质量的错误报告、翻译审查、文档改进和可复制的导出装置都是特别有用的贡献。

## 已知限制

- 未知的自定义 LaTeX 宏可能需要可读的整个公式后备，而不是本机 Word 方程。
- DOCX 导入保留受支持的结构、合并的单元格和 OMML，但它无法保留每个原始 Word 布局、嵌入对象、页面设置或样式。
- 不受支持的 Word OMML 仍然可见且可审查，但它不会默默地转换为猜测的公式。
- TXT 无法携带本机 Word 表或可编辑方程。
- 支持 Markdown、TXT 和 DOCX 格式互转。二进制 DOC 输入仅桌面版支持，且需要本地 LibreOffice；Web 端支持最大 20 MiB 的 Markdown、TXT 和 DOCX 文件。
- Windows x64 安装包未签名。macOS arm64 ZIP 未签名且未经公证，首次打开时系统可能要求确认。

## 常见问题解答

**我需要在线吗？** 不需要。本地清理、预览和本地导出可以离线工作。仅当您选择的操作（例如 AI 优化或打开外部链接）时才需要联网。

### 我的文字会自动上传吗？

**我的文档会被上传吗？** 不适用于正常的本地处理。仅当您通过自己的提供商显式调用 AI 优化时，才会发生第三方请求。

### 是否需要 API 密钥？

**我需要 API 密钥吗？** 不需要。只有可选的 AI 优化才需要密钥。

### 支持哪些文档？

**为什么建议使用 Word 导出？** DOCX 比 TXT 更忠实地保留恢复的层次结构、本机表和支持的可编辑方程。

### 方程可以编辑吗？

**公式是否可编辑？** 支持的公式导出为 Word OMML 方程。在发布文档之前检查未知的自定义宏。

### 如何切换语言或主题？

使用桌面 UI 中的语言和主题控件。运行时切换保留当前文档和清理选择。

### 我怎样才能做出贡献？

**如何报告问题？** 使用问题模板并包含最小的非敏感示例以及预期结果。

## 贡献

欢迎贡献：错误报告、重点修复、测试、文档、翻译和平台研究。在打开拉取请求之前阅读 [CONTRIBUTING.md](CONTRIBUTING.md)，在报告漏洞之前阅读 [SECURITY.md](SECURITY.md)。

如果 CleanText Studio 可以节省您的时间，**星** 可以帮助其他开发人员发现它并支持持续维护。 ⭐

## 展示和发布材料

- [为什么 CleanText Studio？](docs/showcase.md)
- [GitHub 启动副本](docs/launch/github-launch.md)
- [开源启动套件](docs/launch/README.md)
- [翻译词汇表](docs/TRANSLATION_GLOSSARY.md)

## 许可证

CleanText Studio 可在 [MIT License]（许可证）下使用。请参阅 [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) 了解依赖项和字体声明。

> 欢迎社区协助审校本 README 的中文表述。
