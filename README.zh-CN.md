<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio 标志"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>面向人类与 AI Agent 的开源文档与 Markdown 工作台。</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिंदी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">MIT 许可证</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">在线使用 Web 工作台</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">下载桌面版</a> · <a href="docs/USER_GUIDE.md">用户指南</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [最新发行版](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![CleanText Studio 桌面工作区](assets/screenshots/current/locale-main-zh-CN.png)

CleanText Studio 可将复制来的文字和工作文档整理为结构清晰的 Markdown、TXT 与 Word 文件。桌面版提供完整的文档清理和转换；Web 版可在浏览器中本地处理文件并导出。

<!-- topic:why -->
## 为什么选择 CleanText Studio

- 清理复制文本或 AI 草稿时，保留有用的标题、列表、表格、代码、链接及受支持的公式。
- 在 Markdown、TXT 与 DOCX 之间转换，查看转换诊断，并使用保留指令和代码的 Agent-ready Markdown 预设。
- 导出前先检查结果。桌面版还可通过本机安装的 LibreOffice 读取旧式二进制 DOC。

<!-- topic:features -->
## 主要功能

- **文本清理：** 按需处理 Markdown 标记、段落、URL 和零散操作标签。
- **文档结构：** 统一文档树在预览和导出过程中保留标题、列表、表格、合并单元格、链接及受支持的 Word 公式。
- **格式转换：** 支持 Markdown、TXT、DOCX 输入与输出；受支持的公式可导出为可编辑的 Word 公式。无法完整保留的内容会通过诊断提示，可能需要人工检查。
- **可选 AI 优化：** 使用自己的密钥配置服务商；发送前可查看并确认文本。AI 建议不会悄悄替换本地结果。
- **界面：** 支持 12 种语言（含阿拉伯语 RTL），以及浅色、深色和跟随系统主题。

<!-- topic:desktop -->
<!-- topic:web -->
## 桌面版与 Web 版

| 能力 | 桌面版 | Web 版 |
| --- | --- | --- |
| 输入与输出 | Markdown、TXT、DOCX | Markdown、TXT、DOCX |
| 二进制 `.doc` | 需要本机安装 LibreOffice | 不支持 |
| 批量转换 | 文件队列 | 每次处理一个文件 |
| 清理 | 完整的结构化清理 | 浏览器内清理流程 |
| 文件限制 | 取决于系统可用资源 | 每个文件 20 MiB |
| Word 结构 | 原生表格、受支持的合并单元格和 OMML 公式 | 可能简化 Word 专有对象；公式以文本表示 |
| AI 优化 | 可选自带密钥（BYOK）服务商 | 不提供 |
| 语言与主题 | 12 种语言；浅色、深色、跟随系统 | 12 种语言；浅色、深色、跟随系统 |

Web 版在浏览器 Web Worker 中本地处理文档，不会上传文件。格式支持与保真边界见[转换指南](docs/DOCUMENT_CONVERSION.md)。

<!-- topic:download -->
## 下载与快速开始

可直接打开 [Web 工作台](https://sirizhao.github.io/CleanText-Studio/)。桌面版请从 [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest) 下载：

- Windows x64 安装版与便携版 ZIP
- macOS Apple Silicon ZIP
- Linux x86_64 tar.gz
- Web 离线 ZIP

发行版 **v2.5.5-r1** 使用修订版安装包，应用版本仍为 **2.5.5**；原始 `v2.5.5` 标签及其安装包彼此独立。请从同一发行页面下载 `SHA256SUMS.txt`，核对文件哈希。Windows 安装包未签名；macOS 安装包未签名、未经公证。

从源码开发请使用 Python 3.12：

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

<!-- topic:privacy -->
## 隐私

文本清理和文档转换在本机运行。Web 版文件保留在浏览器内。只有在桌面版主动选择 AI 优化、查看并确认请求后，所选文本才会发送至用户配置的服务商；对方如何处理数据由其政策决定。在受支持的平台上，API 密钥保存在系统凭据库，也可仅保留于当前会话，不写入普通设置 JSON。详见 [AI 与隐私说明](docs/AI_PRIVACY.md)。

<!-- topic:developer -->
## 开发与贡献

桌面端采用 Python 和 PySide6；静态 Web 端采用 TypeScript、Vite 与浏览器 Worker。核心代码位于 `src/cleantext_studio/`，Web 代码位于 `web/src/`。请从[开发指南](docs/DEVELOPMENT.md)、[架构说明](docs/ARCHITECTURE.md)和[贡献指南](CONTRIBUTING.md)开始。

运行检查：`ruff check .`、`mypy src`、`python -m pytest`。在 `web/` 中运行 `npm ci`、`npm test`、`npm run build` 和 `npm run e2e`。

<!-- topic:license -->
## 项目信息

本项目采用 [MIT 许可证](LICENSE)。另请参阅[更新记录](CHANGELOG.md)、[安全政策](SECURITY.md)、[第三方许可证](THIRD_PARTY_LICENSES.md)和[第三方声明](THIRD_PARTY_NOTICES.md)。欢迎提交问题、范围明确的修复、文档改进和本地化贡献。
