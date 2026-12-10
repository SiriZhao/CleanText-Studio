<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio 標誌"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>整理好文件，接著就能好好運用。</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">MIT 授權</a> · Tauri 2 · React · Rust · Python sidecar · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">立即線上試用</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">下載桌面版</a> · <a href="docs/USER_GUIDE.md">使用指南</a></p>

<!-- release:begin -->
**CleanText Studio 3.0.0** · [v3.0.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) · [最新發行版](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![CleanText Studio 文字清理工作區](assets/screenshots/current/v3-cleanup-light.png)

CleanText Studio 是開放原始碼的文字與文件工作區，可將複製的內容和日常文件整理成清楚、有結構的 Markdown、TXT 與 Word 檔案。你可以清理文字、轉換格式、預覽結果並檢查文件結構。桌面版適合批次處理及較完整的 Word 文件工作流程；Web 版免安裝，可在瀏覽器中處理單一檔案。

[**立即線上試用**](https://sirizhao.github.io/CleanText-Studio/) · [**下載桌面版**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [閱讀使用指南](docs/USER_GUIDE.md)

如果 CleanText Studio 為你的學習、工作或開發帶來便利，歡迎在 [GitHub 點亮 Star](https://github.com/SiriZhao/CleanText-Studio)，讓更多人找到這個專案。

<!-- topic:toc -->
## 本頁導覽

[為什麼使用](#為什麼使用-cleantext-studio) · [主要功能](#主要功能) · [桌面版與-web-版](#桌面版與-web-版) · [五分鐘入門](#五分鐘快速上手) · [適用對象](#適用對象) · [格式支援](#格式支援矩陣) · [效果範例](#可重現的處理範例) · [技術架構](#技術架構概覽) · [隱私](#隱私與資料掌控) · [常見問題](#常見問題) · [參與貢獻](#參與貢獻)

<!-- topic:why -->
## 為什麼使用 CleanText Studio

從網頁、聊天工具或 AI 助理複製文字時，常會帶來不自然的換行、多餘的 Markdown 標記，以及格式不一致的清單。Word 文件中的標題、表格儲存格和公式也不只是一般字元；單純尋找與取代，很難分辨哪些結構有用、哪些只是格式雜訊。

CleanText Studio 將清理與格式轉換整合在可檢視的工作區中。你可以預覽文件結構、查看轉換診斷，再決定是否匯出。Markdown 是帶有輕量標記的純文字格式，可表示標題、清單、連結、程式碼與表格；DOCX 則是 Word 的可編輯文件格式。兩者互轉，有助於後續編輯、分享，或整理 AI 工作流程所需的內容。

Web 工作區可直接試用，不必安裝桌面程式；兩個版本都不需要註冊 CleanText Studio 帳號。專案採 MIT 授權。基本清理與轉檔不需要 AI 服務、API 金鑰，也不必支付模型服務費用。

<!-- topic:features -->
## 主要功能

- **文字清理：** 依需要處理 Markdown 標記、段落換行、URL 和零散的操作標籤。完成後可比對來源與結果，再複製或匯出。
- **保留文件結構：** 將標題、段落、清單、連結、程式碼、表格和支援的公式視為文件內容處理，不會一味刪除符號。
- **常用格式轉換：** 支援匯入、匯出 Markdown、TXT 與 DOCX。轉換診斷會提醒可能需要再次檢查的內容。
- **表格與公式：** 桌面版可處理原生 Word 表格、支援的合併儲存格，以及可辨識的 LaTeX 風格或 Word OMML 公式。支援的公式可匯出為可編輯的 Word 公式，但不代表完整支援 LaTeX。
- **Agent-ready Markdown：** 確定性預設模式可整理可辨識的步驟與清單，同時保留圍欄程式碼、路徑及指令。它不會呼叫、控制或正式整合 Codex、Claude Code 等 Agent。
- **選用 AI 潤飾：** 桌面版可由使用者設定服務提供者與自己的金鑰；檢視所選文字及請求資訊並確認後才會傳送。AI 建議須經檢查才會採用。
- **多語言介面：** 桌面版與 Web 版皆支援 12 種語言（含阿拉伯文 RTL），並提供淺色、深色或跟隨系統的佈景主題。



- **AI 寫作與提示詞工作室：** v3.0.0 候選版新增桌面端校對、潤飾、改寫與修改審閱工作區，並提供可在桌面端及 Web 使用的提示詞編輯。模型設定與推論需要桌面應用程式；雲端服務需設定自己的服務商憑證。

<!-- topic:desktop -->
<!-- topic:web -->
## 桌面版與 Web 版

| 功能 | 桌面版 | Web 版 |
| --- | --- | --- |
| Markdown、TXT、DOCX 輸入與輸出 | 支援 | 支援 |
| 舊式二進位 `.doc` | 支援，需在本機安裝 LibreOffice | 不支援 |
| 多檔案處理 | 檔案佇列 | 一次處理一個檔案 |
| 單一檔案大小限制 | 依系統可用資源而定 | 20 MiB |
| Word 表格及合併儲存格 | 原生表格及支援的合併結構 | 匯入結構可能會正規化 |
| Word 公式 | 支援的 OMML 可保留為可編輯公式 | 公式以文字呈現 |
| 選用 AI 潤飾 | 支援自訂服務提供者 | 不提供 |
| 語言與佈景主題 | 12 種；淺色、深色、跟隨系統 | 12 種；淺色、深色、跟隨系統 |

Web 版是靜態瀏覽器應用程式，使用 Web Worker 在瀏覽器本機處理所選檔案；清理與轉檔流程不會上傳檔案內容。開啟託管網站仍會向網站主機發出一般請求，也不保證可離線使用。臨時或單檔任務可先用 Web 版；需要佇列、舊式 `.doc`、較完整的 Word 結構處理或選用 AI 潤飾時，請選擇桌面版。

![CleanText Studio 文件轉換工作區](assets/screenshots/current/desktop-conversion.png)

<!-- topic:getting-started -->
## 五分鐘快速上手

### 線上試用

1. 開啟 [CleanText Studio Web 工作區](https://sirizhao.github.io/CleanText-Studio/)，不必註冊帳號或提供 API 金鑰。
2. 在側邊欄選擇 **Text Cleaning**（文字清理）或 **Document Conversion**（文件轉換）。
3. 將文字貼到來源區，或選擇 **Open file**（開啟檔案），匯入不超過 20 MiB 的 Markdown、TXT 或 DOCX 檔案。
4. 轉檔時選擇目標格式，並視需要選用 **Agent-ready Markdown** 等預設模式。
5. 按 **Clean text**（清理文字）或 **Convert**（轉換），檢視預覽與診斷資訊，再按 **Copy**（複製）或 **Download**（下載）。

粗體英文是目前英文介面的實際標籤；軟體也提供其他語言介面。Web 版不支援二進位 `.doc`、批次處理或 AI 潤飾；部分 Word 專屬物件可能會簡化，公式則以文字匯出。詳細限制請見[文件轉換指南](docs/DOCUMENT_CONVERSION.md)。

### 教學一：整理從 AI 工具複製的文字

進入 **Text Cleaning**，貼上草稿，依文字來源選擇清理選項並執行。使用文字或文件預覽比對來源與結果，檢查標題、清單、連結和公式，再複製或匯出為 Markdown、TXT 或 DOCX。確認匯出檔無誤之前，請保留原始文件。

### 教學二：將 Markdown 轉成可編輯的 Word 檔

進入 **Document Conversion**，開啟 `.md` 檔，將目標格式設為 DOCX，並選擇適合來源文件的結構預設模式。轉換後檢視預覽、診斷、表格與公式，再下載檔案並以 Word 或其他 DOCX 編輯器檢查。轉換不保證分頁或版面完全相同。

### 教學三：準備 Agent 工作流程使用的 Markdown

在桌面版 **Document Conversion** 中開啟 TXT 或 DOCX，選擇 Markdown 輸出及 **Agent-ready Markdown** 預設模式。匯出前檢查標題、步驟、清單、程式碼區塊、路徑和診斷資訊，再將 Markdown 放入你所用 Agent 的上下文或任務說明。CleanText Studio 負責整理文件；Agent 仍由你另外執行。

<!-- topic:download -->
## 下載與安裝

請從[最新 GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest)下載：

- **Windows x64：** `CleanText-Studio-v3.0.0-Windows-x64-Setup.exe`，用於標準安裝的 Inno Setup 安裝程式。
- **macOS Apple Silicon（arm64）：** `CleanText-Studio-v3.0.0-macOS-arm64.dmg`。
- **Linux x86_64（Ubuntu 24.04）：** `CleanText-Studio-v3.0.0-Linux-x86_64.deb`。
- **Web：** `CleanText-Studio-v3.0.0-Web.zip`，Web 工作台的離線複本；不保證完全離線執行。

自 v3.0.0 起，桌面發行僅提供標準安裝包，不再提供免安裝 ZIP、macOS ZIP 或 Linux tar.gz；舊版便攜包與封存仍可在發行歷史中取得。每個安裝包都附帶 `BUILD_MANIFEST.json`，標示精確的原始碼提交與標籤。

Windows 套件未簽署；macOS 套件未簽署且未經公證，因此系統可能顯示安全提醒。請確認檔案來自官方 Release 並核對雜湊值，不要關閉系統安全保護。Windows 安裝版可在系統設定中解除安裝；免安裝版刪除解壓資料夾即可。macOS 解壓後請遵循系統正常安全流程。Linux 若提示缺少系統程式庫，請查看 Release 說明。

從同一發行頁下載 `SHA256SUMS.txt`，比對套件計算出的雜湊值。Windows PowerShell 範例：

```powershell
Get-FileHash .\CleanText-Studio-v3.0.0-Windows-x64-Setup.exe -Algorithm SHA256
```

雜湊比對可確認檔案是否符合發布的校驗值，但不等同程式碼簽署。更多資訊請見[建置與發行指南](docs/RELEASE.md)。

<!-- topic:privacy -->
## 隱私與資料掌控

基本文字清理、預覽及文件轉換皆在本機執行。Web Worker 會在瀏覽器中處理所選檔案；清理及轉檔流程不會上傳檔案內容。開啟線上工作區仍會向託管網站發出一般網頁請求，且不保證可離線使用。

AI 潤飾是桌面版的選用功能。使用者設定服務提供者、選取文字、檢視請求並確認後，所選文字才會傳送至設定的服務。服務端如何保留或使用資料，以其政策為準。平台支援時，API 金鑰會存入作業系統憑證儲存區；也可只保留於目前工作階段，不會寫入一般設定 JSON。敏感資訊掃描僅盡力檢查，並非安全保證。傳送前請確認文字與服務提供者。

請參閱[隱私說明](docs/PRIVACY.md)、[AI 資料處理](docs/AI_PRIVACY.md)、[API 設定](docs/API_CONFIGURATION.md)及[安全政策](SECURITY.md)。

<!-- topic:scenarios -->
## 適用對象

| 使用者 | 常見任務 | 建議操作 |
| --- | --- | --- |
| 一般電腦使用者 | 整理從網頁或聊天複製的斷行文字 | 貼上內容、檢視預覽，再複製或下載 |
| 學生 | 整理課堂筆記與複習資料 | 保留標題與清單，再匯出可編輯的 DOCX |
| 研究人員 | 將支援的公式與表格移入 Word | 使用桌面版轉換，檢查公式與表格診斷 |
| 辦公室工作者 | 整理會議記錄、報告及文件 | 開啟 TXT、Markdown 或 DOCX，檢查後匯出 |
| 寫作者 | 在常見文件格式間整理草稿 | 比對文件預覽後再分享 |
| AI 工具使用者 | 準備任務說明及專案上下文 | 匯出 Agent-ready Markdown，並檢查程式碼與路徑 |
| 開發者 | 整理規格文件及儲存庫筆記 | 讓標題、連結、清單和程式碼區塊易於閱讀 |

<!-- topic:conversion -->
## 格式支援矩陣

下表列出可使用的來源與目標格式。二進位 `.doc` 是較舊的 Word 格式，並不是 DOCX 的另一個名稱。

| 來源 | 桌面版目標格式 | Web 版目標格式 | 備註 |
| --- | --- | --- | --- |
| Markdown | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 解析文件結構以供預覽與匯出 |
| TXT | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 結構辨識依內容及預設模式而異 |
| DOCX | Markdown、TXT、DOCX | Markdown、TXT、DOCX | Web 匯入可能簡化 Word 專屬物件 |
| 二進位 `.doc` | Markdown、TXT、DOCX，需本機 LibreOffice | 不支援 | 需另外安裝 LibreOffice |

桌面版以結構化文件樹處理支援的內容，可保留原生表格、支援的合併儲存格及可辨識公式。頁首、頁尾、文字方塊、註解、欄位、註腳、圖片、複雜表格版面或不支援的公式可能無法完整往返；Markdown 本身也無法表示所有 Word 版面。請檢查診斷，並在目標編輯器中開啟重要輸出。任何格式組合都不保證無損或像素級相同。詳情請見[文件轉換指南](docs/DOCUMENT_CONVERSION.md)。

<!-- topic:examples -->
## 可重現的處理範例

Agent-ready Markdown 預設模式會依規則辨識常見的編號步驟並整理結構，不會要求模型改寫內容。

**輸入文字**

```text
1. 專案目標
說明對象與範圍。
2. 限制條件
保持來源檔案不變。
```

**桌面轉換器的實際輸出**

```markdown
# 專案目標
說明對象與範圍。
## 限制條件
保持來源檔案不變。
```

預設模式也會保留一般操作清單的內容：

```text
- 檢查來源
- 查看警告
- 匯出結果
```
清單在 Markdown 中仍維持原樣，不會轉成標題，也不會交由模型改寫。

對於 `$x^2 + y^2 = z^2$` 這類支援的公式，桌面 DOCX 流程可能匯出為可編輯的 Word 公式。請依診斷與實際輸出確認；這不表示完整支援 LaTeX，Web 版會將公式表示為文字。

<!-- topic:architecture -->

## 技術架構概覽

桌面端使用 Tauri 2、React 與 TypeScript 建構介面，由 Rust 宿主連接具版本的 JSON Lines Python sidecar，提供文件處理與模型功能。Web 端是靜態 React/Vite 應用程式，使用 TypeScript Web Worker 在瀏覽器本機執行文字清理與支援的格式轉換。提示詞編輯可在 Web 使用，模型設定與推論僅於桌面端提供。

```text
web/src/                 React UI, TypeScript workers, localization
web/src-tauri/           Rust/Tauri desktop host
web/src-tauri/python/    JSON Lines bridge to the Python sidecar
src/cleantext_studio/    Python document and intelligence modules
```

<!-- topic:limitations -->
## 已知限制

- 結構化轉換不保證無損，也不保證版面像素級一致。
- Web 一次處理一個檔案，單檔限制為 20 MiB；不支援 `.doc` 或 AI 潤飾。
- Web 匯入 DOCX 時可能簡化 Word 專屬物件；公式匯出為文字，不是可編輯的 OMML 公式。
- 桌面版轉換二進位 `.doc` 需要在本機安裝 LibreOffice。
- 只有支援的公式才能解析並匯出為可編輯的 Word 公式；格式錯誤或不支援的公式需人工檢查。
- 部分文件物件可能簡化或省略；請查看診斷，並在目標程式中檢查重要結果。
- 選用 AI 潤飾需要自行設定服務，且服務可能收費；專案不提供 API 金鑰。

<!-- topic:faq -->
## 常見問題

**CleanText Studio 免費嗎？需要註冊嗎？**

專案採 MIT 授權。使用 Web 工作區或桌面程式都不需要註冊 CleanText Studio 帳號。

**一定要使用 AI 或 API 金鑰嗎？**

不需要。清理與轉檔不依賴 AI。只有選擇設定桌面版 AI 潤飾時才需要自己的金鑰。

**檔案會上傳嗎？**

清理與轉檔流程在本機執行，Web 版也透過瀏覽器 Worker 處理。若確認 AI 潤飾請求，所選文字會傳送至設定的服務提供者。

**支援 Word 文件和公式嗎？**

桌面版與 Web 版都支援 DOCX，但保真能力不同。桌面版可保留支援的結構，並將可辨識公式匯出為可編輯的 Word 公式；Web 版可能簡化 Word 物件，公式以文字呈現。二進位 `.doc` 需桌面版和本機 LibreOffice。

**為什麼匯出的 Word 版面不同？**

Word 含有 Markdown 或瀏覽器轉換器無法表示的版面與物件。請查看診斷和[格式說明](docs/DOCUMENT_CONVERSION.md)，再用 DOCX 編輯器檢查匯出檔。

**為什麼系統提醒我下載可能有風險？**

目前 Windows 套件未簽署；macOS 套件未簽署且未經公證。請從官方 Release 下載並比對雜湊值，遵循作業系統指引，不要停用安全防護。

**如何變更語言或佈景主題？**

開啟 **Settings**，選擇介面語言或 **Light**、**Dark**、**System**。兩個版本都提供 12 種語言及這三種主題選項。

<!-- topic:contribute -->
## 參與貢獻

不會寫程式也能協助專案。你可以試用功能、分享實際情境、回報可重現的問題，或指出不自然的翻譯。改善文件與在地化同樣是有價值的貢獻。

1. 先查看[現有 Issues](https://github.com/SiriZhao/CleanText-Studio/issues) 和 Pull Requests；較大的修改可先討論。
2. 回報 Bug 時，請在[問題回報頁](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml)提供版本、作業系統、重現步驟、預期結果和實際結果。
3. 開發者可 Fork 儲存庫、建立範圍明確的分支、補上或更新測試，再送出 Pull Request。
4. 開始前請閱讀[貢獻指南](CONTRIBUTING.md)、[開發指南](docs/DEVELOPMENT.md)及[翻譯指南](docs/TRANSLATION_GUIDE.md)。

請勿在公開 Issue 附上私人文件、API 金鑰、個人資料或未遮蔽的記錄檔。安全漏洞請依 [SECURITY.md](SECURITY.md) 私下回報。如果專案對你有幫助，歡迎在 [GitHub 點亮 Star](https://github.com/SiriZhao/CleanText-Studio)，讓更多人認識它。

<!-- topic:developer -->
## 開發者入口

桌面端使用 Python 3.12 與 PySide6；靜態 Web 端使用 TypeScript、Vite 和瀏覽器 Web Worker，CI 固定使用 Node.js 24.14.0。可從[開發指南](docs/DEVELOPMENT.md)、[架構說明](docs/ARCHITECTURE.md)、[文件轉換說明](docs/DOCUMENT_CONVERSION.md)及[貢獻指南](CONTRIBUTING.md)開始。

在 Windows 建立環境並執行桌面程式：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

在儲存庫根目錄啟動 Web 開發伺服器：

```sh
cd web
npm ci
npm run dev
```

主要檢查命令為 `ruff check .`、`mypy src` 與 `python -m pytest`。在 `web/` 中執行 `npm test`、`npm run build` 和 `npm run e2e`。CI 另會檢查在地化、固定的清理行為、轉換回歸、相依套件安全和支援平台的封裝。平台矩陣與門檻以工作流程為準；本機通過不代表已在其他作業系統驗證。

<!-- topic:license -->
## 專案資訊

CleanText Studio 採用 [MIT 授權](LICENSE)。專案歷史請見[更新紀錄](CHANGELOG.md)，漏洞回報方式見[安全政策](SECURITY.md)，相依套件歸屬見[第三方授權](THIRD_PARTY_LICENSES.md)與[第三方聲明](THIRD_PARTY_NOTICES.md)，已發行的軟體套件見 [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases)。維護者：SiriZhao。歡迎提供聚焦的 Bug 回報、文件改善與在地化貢獻。
