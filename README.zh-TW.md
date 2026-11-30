<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio 標誌"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>為人類與 AI Agent 打造的開源文件與 Markdown 工作區。</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिंदी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">MIT 授權</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">開啟 Web 工作區</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">下載桌面版</a> · <a href="docs/USER_GUIDE.md">使用指南</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [最新發行版](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![CleanText Studio 桌面工作區](assets/screenshots/current/locale-main-zh-TW.png)

CleanText Studio 可將複製的文字與工作文件整理成結構清楚的 Markdown、TXT 和 Word 檔案。桌面版提供完整的文件清理及轉換；Web 版則能在瀏覽器中本機處理檔案並匯出。

<!-- topic:why -->
## 為什麼使用 CleanText Studio

- 清理複製文字或 AI 草稿時，保留有用的標題、清單、表格、程式碼、連結及支援的公式。
- 在 Markdown、TXT 與 DOCX 之間轉換、查看診斷資訊，並使用保留指令和程式碼的 Agent-ready Markdown 預設模式。
- 匯出前先檢視結果。桌面版也可透過本機安裝的 LibreOffice 讀取舊式二進位 DOC。

<!-- topic:features -->
## 主要功能

- **文字清理：** 依需求處理 Markdown 標記、段落、URL 和零散的操作標籤。
- **文件結構：** 統一的文件樹在預覽與匯出時保留標題、清單、表格、合併儲存格、連結及支援的 Word 公式。
- **格式轉換：** 支援 Markdown、TXT、DOCX 輸入與輸出；支援的公式可匯出為可編輯的 Word 公式。無法完整保留的內容會列入診斷，可能需要人工檢查。
- **選用 AI 潤飾：** 使用自己的金鑰設定服務提供者；傳送前可檢視並確認文字。AI 建議不會逕自取代本機結果。
- **介面：** 支援 12 種語言（含阿拉伯文 RTL），以及淺色、深色或跟隨系統的佈景主題。

<!-- topic:desktop -->
<!-- topic:web -->
## 桌面版與 Web 版

| 功能 | 桌面版 | Web 版 |
| --- | --- | --- |
| 輸入與輸出 | Markdown、TXT、DOCX | Markdown、TXT、DOCX |
| 二進位 `.doc` | 需要本機安裝 LibreOffice | 不支援 |
| 批次轉換 | 檔案佇列 | 一次處理一個檔案 |
| 清理 | 完整的結構化清理 | 瀏覽器內的清理流程 |
| 檔案限制 | 取決於系統可用資源 | 每個檔案 20 MiB |
| Word 結構 | 原生表格、支援的合併儲存格及 OMML 公式 | 可能簡化 Word 專屬物件；公式以文字呈現 |
| AI 潤飾 | 可選用自帶金鑰（BYOK）服務提供者 | 不提供 |
| 語言與佈景主題 | 12 種語言；淺色、深色、跟隨系統 | 12 種語言；淺色、深色、跟隨系統 |

Web 版在瀏覽器的 Web Worker 中本機處理文件，不會上傳檔案。格式支援範圍與保真限制請見[轉換指南](docs/DOCUMENT_CONVERSION.md)。

<!-- topic:download -->
## 下載與快速開始

可直接開啟 [Web 工作區](https://sirizhao.github.io/CleanText-Studio/)。桌面版請前往 [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest)：

- Windows x64 安裝程式與免安裝 ZIP
- macOS Apple Silicon ZIP
- Linux x86_64 tar.gz
- Web 離線 ZIP

發行標籤 **v2.5.5-r1** 對應修訂版套件，應用程式版本仍為 **2.5.5**；原始 `v2.5.5` 標籤與套件並未混用。請從同一發行頁下載 `SHA256SUMS.txt` 並核對檔案雜湊。Windows 套件未簽署；macOS 套件未簽署且未經公證。

從原始碼開發請使用 Python 3.12：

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
## 隱私

文字清理與文件轉換都在本機執行。Web 版檔案留在瀏覽器中。只有在桌面版主動選擇 AI 潤飾並檢視、確認請求後，所選文字才會傳送至自行設定的服務提供者；資料如何處理由該服務的政策決定。系統支援時，API 金鑰會存放於作業系統憑證儲存區，也可只保留在目前工作階段，不會寫入一般設定 JSON。詳見 [AI 與隱私說明](docs/AI_PRIVACY.md)。

<!-- topic:developer -->
## 開發與貢獻

桌面端使用 Python 和 PySide6；靜態 Web 端使用 TypeScript、Vite 和瀏覽器 Worker。核心程式碼位於 `src/cleantext_studio/`，Web 程式碼位於 `web/src/`。請先閱讀[開發指南](docs/DEVELOPMENT.md)、[架構說明](docs/ARCHITECTURE.md)和[貢獻指南](CONTRIBUTING.md)。

執行檢查：`ruff check .`、`mypy src`、`python -m pytest`。在 `web/` 中執行 `npm ci`、`npm test`、`npm run build` 和 `npm run e2e`。

<!-- topic:license -->
## 專案資訊

本專案採用 [MIT 授權](LICENSE)。另請參閱[變更紀錄](CHANGELOG.md)、[安全政策](SECURITY.md)、[第三方授權](THIRD_PARTY_LICENSES.md)與[第三方聲明](THIRD_PARTY_NOTICES.md)。歡迎回報問題、提交明確聚焦的修正、改善文件或協助在地化。
