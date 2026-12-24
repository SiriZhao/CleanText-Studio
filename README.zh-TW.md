<p align="center"><img src="assets/logo/cleantext-studio.png" width="72" alt="CleanText Studio 標誌"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>在本機整理複製的文字，將 Markdown 轉為可編輯的 Word 文件，逐一檢視 AI 的修改。</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI 狀態"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="最新版本"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-see%20LICENSE-blue.svg" alt="MIT 授權"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/"><strong>開啟網頁工作區</strong></a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>下載桌面版</strong></a> · <a href="#快速上手">快速上手</a> · <a href="#cli--mcp">CLI &amp; MCP</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>正式版下載 · v3.5.0</strong></a> · <a href="docs/README.md">指南與範例</a> · <a href="docs/release/v3.5.1.zh-CN.md"><strong>v3.5.1 預告</strong></a></p>

<!-- topic:product -->

貼上聊天內容，或開啟 Markdown、TXT、DOCX 檔案。對照原文與預覽，確認標題、表格及公式後，複製結果或匯出文件。清理與轉換都在裝置上完成，無須帳號、API 金鑰或模型。

![v3.5.0 的文字清理工作區，左側是來源文字，右側是結構化的文件預覽](assets/screenshots/current/v3-cleanup-light.png)

<!-- topic:toc -->

## 本頁導覽

[v3.5.0 的新功能](#v350-的新功能) · [試試少了分隔列的表格](#試試少了分隔列的表格) · [核心工作區](#核心工作區) · [產品導覽](#產品導覽) · [桌面版與網頁版](#桌面版與網頁版) · [下載與安裝](#下載與安裝) · [快速上手](#快速上手) · [CLI & MCP](#cli--mcp) · [隱私](#隱私與本機優先) · [架構](#架構) · [品質](#品質與工程) · [常見問題](#常見問題) · [貢獻](#貢獻) · [開發者](#給開發者)

<!-- topic:whats-new -->

**[v3.5.1 預告](docs/release/v3.5.1.zh-CN.md)** · 匯出 Word 時，帶單位的測量值會保留在原句中。

## v3.5.0 的新功能

- 兩個版本共用 Rust 表格剖析器，能補回部分表格缺少的分隔列，也能辨識程式碼與公式中的直線符號。Word 轉換更能保留合併儲存格、連結與文字樣式。
- **AI 寫作（AI Writing）** 支援單欄專注編輯和雙欄比對。**指令工坊（Prompt Studio）** 從任務說明和範本開始，需要時再展開變數、資產庫與檢查工具。
- 使用 `cts` 批次轉換文件，或透過 `cts-mcp` 連接本機用戶端。兩者都使用桌面版的文件引擎。

[v3.5.0 · EN](docs/release/v3.5.0.en.md) · [v3.5.0 · 中文](release-notes.md) · [變更記錄](CHANGELOG.md) · [使用指南 (中文)](docs/USER_GUIDE.md)

<!-- topic:why -->

## 試試少了分隔列的表格

在「格式轉換」開啟 [field-notes.md](evaluation/showcase/field-notes.md?plain=1)，匯出 DOCX，再與[範例 Word 文件](reports/showcase/automation/direct.docx?raw=1)比對。表格應有 3 列 3 欄，程式碼 `a|b` 會留在同一個儲存格。表內兩個公式和下方的加總公式都能在 Word 中編輯。

[Web · DOCX](reports/showcase/web-field-notes.docx?raw=1) · [Desktop · DOCX](reports/showcase/desktop/desktop.docx?raw=1) · [MCP · DOCX](reports/showcase/automation/agent.docx?raw=1) · [Markdown](reports/showcase/web-field-notes.md?plain=1)

<!-- topic:features -->

## 核心工作區

### 文字清理(Text cleanup)

選擇要怎麼處理 Markdown 標記、emoji、破碎的操作標籤、獨立 URL、段落換行與數學式。以文字或結構化預覽比對來源與結果，再複製或匯出 TXT、Markdown 或 DOCX。按 `Ctrl + Enter` 執行處理。清理是確定性的，不需要任何 AI 服務。

### 格式轉換(File conversion)

兩個版本的轉換佇列都可加入最多 100 個檔案，切換檔案時保留個別草稿。Markdown、TXT 與 DOCX 可以互轉，轉換後可檢視預覽與警告。處理舊版 `.doc` 需要桌面版和本機安裝的 LibreOffice。 [Markdown ↔ DOCX](docs/DOCUMENT_CONVERSION.md)

### AI 寫作(AI Writing)

- **工具:** 校對、潤飾、縮短、擴展、依風格改寫、翻譯、語言修正，以及一條自訂指令。進階控制可依工具設定強度、對象、目標、長度與輸出結構。
- **保護:** 可以把標題、清單、Markdown、表格與名稱釘選起來，讓改寫不會把它們壓平。
- **選取優先:** 啟用「處理選區」就只傳送你標記起來的部分;請求預覽會在確認前顯示服務供應商、模型與大小。
- **審閱而非覆寫:** 結果落在獨立的結果窗格，附比較與差異檢視;你可以接受或拒絕變更、套用回來源，或直接匯出。
- **穩定保存狀態:** 切換工作區時草稿會保留;專注模式與共用的輕量分隔線，讓長時間的session仍舊好讀。
- **網頁對桌面:** 編輯、整理與匯出可在瀏覽器進行;模型設定與推論是桌面版功能。

### 指令工坊(Prompt Studio)

- **資產庫:** 提示詞、模板、專案、設定檔、政策、測試與工作流程，支援搜尋、收藏、排序、匯入，以及資產包匯出。
- **結構化建立:** 從一個目標出發，讓快速建立器排出 Objective、Workflow、Requirements、Acceptance Criteria 四個段落;13 種變數型別在組裝時填入佔位符。
- **90 個內建範本，涵蓋 9 個類別**

  程式設計 Agent (24) · 通用 AI (8) · 深度研究 (10) · 學術研究 (10) · 多 Agent (10) · 圖像創作 (8) · Token 與上下文最佳化 (7) · Agent 設定與技能 (9) · 自訂範本 (4)。

  可以用程式設計範本整理重現錯誤的步驟，或用學術範本撰寫審稿回覆。
- **裝得下的情境:** 附上檔案並選取範圍與摘要、帶入專案情境，並套用委派設定檔、政策與工作流程節點。
- **預算與最佳化:** 對著每個提示詞的預算即時估算 token,並提供確定性的最佳化步驟。
- **上線前先測:** 附發現與一鍵修正的靜態檢視、斷言規則(`contains:`、`json`、`maxLength:`)、測試輸入、第二模型比對，以及供模型執行使用的 temperature。
- **有版本的工作:** 儲存版本、還原版本，並檢視欄位級別的差異。
- **誠實界定範圍:** 模板是把提示詞準備好給 Codex、Claude Code 或其他代理使用。CleanText Studio 不會呼叫、控制或正式整合這些代理。

### 設定與模型管理(Settings & model management)

- **外觀:** 系統、淺色或深色主題;十二種介面語言，包含由右至左的阿拉伯文。
- **AI 與模型:** 在桌面版分別下載 Qwen3.5-2B 或 Qwen3.5-4B（GGUF）和 llama.cpp 執行階段。模型可在 CPU 上執行，設定頁會依硬體推薦合適的規格。
- **服務供應商:** 自備金鑰設定 OpenAI、DeepSeek、Anthropic、Gemini 以及相容於 OpenAI 的端點，每個供應商都有預設 base URL 且可回復預設值。
- 桌面版的 AI 連線開關控制模型與執行階段的下載及雲端請求。檢查更新有獨立的設定。
- **儲存:** 工作區備份的匯出與匯入、清除快取。
- **關於與更新:** 版本、發行說明、更新管道(穩定版/Beta 版)與手動檢查。

<!-- topic:showcase -->

## 產品導覽

以下為網頁版英文介面的實際畫面。桌面版共用這套介面。

| AI 寫作 | 指令工坊 |
| --- | --- |
| ![AI 寫作工作區，含校對、潤飾、縮短、擴展與改寫工具](assets/screenshots/current/v3-ai-writing.png) | ![指令工坊中的任務、結構化區塊和已儲存版本](assets/screenshots/current/v3-prompt-studio.png) |

| 用 AI 寫作檢視一段文字 | 文字清理，深色主題 |
| --- | --- |
| ![在 AI 寫作中逐詞比對修訂，選擇要保留的內容](assets/screenshots/current/v3-ai-writing-dark.png) | ![深色主題下的文字清理工作區](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>更多畫面:轉換、設定、行動裝置、由右至左</summary>

![檔案轉換工作區，含來源與文件預覽](assets/screenshots/current/v3-conversion.png)

![設定工作區，含外觀與語言控制](assets/screenshots/current/v3-settings.png)

![網頁版設定中說明模型功能需使用桌面版](assets/screenshots/current/v3-model-settings.png)

![CleanText Studio · v3.5.0](assets/screenshots/current/v3-about.png)

![手機視窗下的網頁工作區](assets/screenshots/current/v3-mobile.png)

![手機視窗下的阿拉伯文由右至左介面](assets/screenshots/current/v3-arabic-rtl.png)

</details>

<!-- topic:desktop -->

<!-- topic:web -->

## 桌面版與網頁版

| 能力 | 桌面版 | 網頁版 |
| --- | --- | --- |
| 附規則控制與預覽的文字清理 | 支援 | 支援 |
| Markdown、TXT、DOCX 輸入與輸出 | 支援 | 支援 |
| 舊式二進位 `.doc` | 支援，需本機 LibreOffice | 不支援 |
| 多個檔案 | 檔案佇列（100） | 檔案佇列（100） |
| 單一檔案大小上限 | 20 MiB | 20 MiB |
| Word 表格與合併儲存格 | 原生表格與支援的合併 | 匯入的結構可能被正規化 |
| Word 公式 | 支援的 OMML 在匯出後仍可編輯 | 3.5 支援部分 OMML，超出範圍時保留文字並提示 |
| AI 寫作的編輯、草稿、差異檢視、匯出 | 支援 | 支援 |
| AI 寫作的模型執行 | 支援，使用你的模型或服務供應商 | 不支援 |
| 指令工坊的建立與確定性組裝 | 支援 | 支援 |
| 以第二模型測試提示詞、即時推論 | 支援 | 不支援 |
| 本機模型下載與管理 | 支援 | 不支援 |
| 雲端服務供應商(BYOK)設定 | 支援 | 不支援 |
| 工作區資料 | 本機應用程式儲存，跨重裝保留(已驗證) | 此裝置的瀏覽器儲存空間 |
| 剪貼簿與原生檔案對話框 | 支援 | 需依瀏覽器權限 |
| 更新檢查與管道 | GitHub Releases · stable / beta | `version.json` |
| 語言與主題 | 12 種;淺色、深色、系統 | 12 種;淺色、深色、系統 |

瀏覽器在本機處理檔案，每個檔案上限 20 MiB。網頁版可編輯草稿、比對修訂和組合提示詞。執行本機模型，或確認後傳送請求給自選的服務供應商，需使用桌面版。

<!-- topic:download -->

## 下載與安裝

<!-- release:begin -->
**CleanText Studio 3.5.0** · [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [最新發行版](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

| 平台 | 安裝檔 | 安裝方式 |
| --- | --- | --- |
| Windows x64 | [`CleanText-Studio-v3.5.0-Windows-x64-Setup.exe`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Windows-x64-Setup.exe) | 執行 Setup,選擇僅本次安裝或為所有使用者安裝;可在 Windows 設定中解除安裝 |
| macOS Apple Silicon (arm64) | [`CleanText-Studio-v3.5.0-macOS-arm64.dmg`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-macOS-arm64.dmg) | 開啟 DMG 並將應用程式拖到「應用程式」;移除該應用程式即完成解除安裝 |
| Linux x86_64 (Ubuntu 24.04) | [`CleanText-Studio-v3.5.0-Linux-x86_64.deb`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Linux-x86_64.deb) | `sudo apt install ./CleanText-Studio-v3.5.0-Linux-x86_64.deb`;用你的套件管理員移除 |
| 離線 Web 封存 | [`CleanText-Studio-v3.5.0-Web.zip`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Web.zip) | 解壓縮後，透過本機 HTTP 伺服器在 `/CleanText-Studio/` 提供檔案。 |

**Python 3.12 · CLI & MCP**

[Windows x64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-win_amd64.whl) · [macOS 15+ arm64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-macosx_15_0_arm64.whl) · [Linux x86_64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-linux_x86_64.whl)

Windows 套件未簽章，macOS 套件為 ad-hoc 簽章且未經公證，因此系統可能會跳出安全性警告。請確認下載來自官方發行並核對其驗證碼;不要關閉系統防護。首次啟動時，只有在你要下載模型或使用雲端服務供應商的情況下，才允許應用程式連線到網路。

請用同一發行版裡的 [`SHA256SUMS.txt`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/SHA256SUMS.txt) 檢查完整性。在 Windows PowerShell 中:

```powershell
Get-FileHash .\CleanText-Studio-v3.5.0-Windows-x64-Setup.exe -Algorithm SHA256
```

這段摘要值能確認檔案符合發布的驗證碼，但並非程式碼簽章。另見[發行與建置指南](docs/RELEASE.md)。

<!-- topic:getting-started -->

## 快速上手

### 在瀏覽器中試用

1. 開啟 [CleanText Studio 網頁工作區](https://sirizhao.github.io/CleanText-Studio/),不需要帳號或 API 金鑰。
2. 在側欄選擇「文字清理(Text cleanup)」或「格式轉換(File conversion)」。
3. 貼上文字，或開啟一個不超過 20 MiB 的 Markdown、TXT、DOCX 檔案。
4. 執行「開始清理」或「開始轉換」,檢視預覽與診斷，再复制或下載。

粗體字是英文介面標籤;應用程式本身提供十二種語言。

### 清理來自 AI 工具的複製文字

開啟「文字清理」,貼上草稿，挑選符合其來源的規則，執行清理。在預覽中檢查標題、清單、URL 與公式，再复制或匯出。在匯出結果經過檢視之前，請先保留原始文字。

### 把 Markdown 轉成可編輯的 Word 檔案

在「格式轉換」加入一個 `.md` 檔案，將目標設為 DOCX,選擇一個結構預設值，接著轉換。檢視摘要與警告、匯出，並在 Word 中開啟結果;若有內容被簡化，診斷會回報表格與公式的情況。

### 用 AI 寫作檢視一段文字

選取一段原文送到「AI 寫作」。在瀏覽器中可從原文建立修訂稿，直接編輯結果。桌面版還可選擇「校對」，交由模型產生修訂稿。開啟差異檢視，逐項選擇要套用到原文的變更。

### 在指令工坊建立提示詞

描述任務、挑選範本並建立提示詞。預覽組合後的全文，再執行靜態檢查。按 `Ctrl+S` 或 `⌘S` 儲存快照，之後可在版本記錄中比對或還原。

### 準備給 AI 代理的工作流程內容

在格式轉換中使用「適用於 AI 代理的 Markdown」預設值，在保留圍欄程式碼、路徑與指令的同時重整編號步驟，再把結果貼進你的代理。這個預設值是確定性的，不會呼叫或控制任何代理。

### 設定模型(桌面版)

開啟「設定與關於」裡的「AI 與模型」,下載一個本機的 Qwen3.5 模型(含依硬體給出的建議),或到「服務供應商」加入你自己的 OpenAI、DeepSeek、Anthropic、Gemini 或與 OpenAI 相容的金鑰。網路開關會同時管住這兩者。

### CLI & MCP

在 Python 3.12 虛擬環境中安裝對應平台的 wheel。使用本機伺服器時加裝 `mcp` 擴充套件。桌面安裝程式不會把這些指令加入 PATH。請在儲存庫根目錄執行範例，並指定尚未使用的輸出檔名。

```sh
cts inspect evaluation/showcase/field-notes.md
cts convert evaluation/showcase/field-notes.md -o notes.docx
cts inspect notes.docx
```

[`cts` · `cts-mcp`](docs/AUTOMATION.md) · [`field-notes.md`](evaluation/showcase/field-notes.md) · [`showcase_automation.py`](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/scripts/showcase_automation.py)

<!-- topic:scenarios -->

## 誰適合使用

| 如果你是…… | 一個典型的任務 | 一個有用的下一步 |
| --- | --- | --- |
| 剛接觸文件工具 | 移除惱人的複製換行 | 貼上文字、檢視預覽、複製檢查過的結果 |
| 學生 | 整理課堂筆記或讀書資料 | 保留標題與清單，再匯出可編輯的 DOCX |
| 研究者 | 把支援的公式與表格搬進 Word | 在桌面版轉換，並檢視公式/表格的診斷 |
| 辦公室工作 | 清理會議記錄或報告 | 開啟 TXT、Markdown 或 DOCX,檢查結構後再匯出 |
| 寫作或出版 | 在常見格式之間搬移草稿 | 分享匯出前先比較文件預覽 |
| 用 AI 編輯 | 安全地校對或改寫一段文字 | 檢視差異並有選擇地接受變更 |
| 提示詞工程 | 建立並測試一個可重複使用的任務提示詞 | 上線前先跑靜態檢視與斷言 |
| 使用程式代理 | 準備任務指令與專案情境 | 匯出「適用於 AI 代理的 Markdown」,檢查程式碼與路徑 |
| 開發軟體 | 整理規格與 repository 筆記 | 讓標題、連結、清單與圍欄程式碼保持易讀 |
| 執行本機模型 | 校對但不把文字傳出去 | 先下載模型與執行階段，再離線使用 Qwen3.5 |

<!-- topic:conversion -->

## 格式支援矩陣

每個支援的來源，都能在標示的用戶端上轉換成列出的目標。二進位 `.doc` 是一種較舊的獨立 Word 格式，並不是 DOCX 的另一個名稱。

| 來源 | 桌面版目標 | 網頁版目標 | 說明 |
| --- | --- | --- | --- |
| Markdown | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 解析後用於結構化預覽與匯出 |
| TXT | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 結構辨識取決於內容與預設值 |
| DOCX | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 瀏覽器匯入可能會簡化 Word 特有的物件 |
| 二進位 `.doc` | Markdown、TXT、DOCX(需本機 LibreOffice) | 不支援 | 需要另行在本機安裝 LibreOffice |

桌面版轉換使用結構化的文件樹。它能保留原生表格、支援的合併儲存格，以及辨識出的公式;但某些頁首、頁尾、文字方塊、批註、欄位、註腳、圖片、複雜的表格排版或不支援的公式，可能無法完整往返。沒有任何格式組合保證像素級相同的轉換。

<!-- topic:examples -->

## 實際範例

確定性的「適用於 AI 代理」預設值，會在不改寫含義的前提下，重組可辨識的編號步驟:

```text
1. 專案目標
說明對象與範圍。
2. 限制條件
保持來源檔案不變。
```

```markdown
# 專案目標
說明對象與範圍。
## 限制條件
保持來源檔案不變。
```

在指令工坊裡，一個「修補錯誤」模板會用你的變數組出 Objective、Workflow、Requirements 與 Acceptance Criteria,附上選取的程式碼範圍，回報 token 估計對照預算，並在上線前執行像 `contains:reproduction steps` 這樣的斷言。

<!-- topic:privacy -->

## 隱私與本機優先

- **預設在你的裝置上執行:** 清理、結構化預覽、轉換、確定性的提示詞組裝、靜態檢視與匯出，都不需要帳號、金鑰或網路。
- **瀏覽器把檔案留在瀏覽器:** 網頁版的 worker 在本機處理你選取的檔案;工作流程不會上傳內容。載入託管的頁面仍會連線到它的主機。
- 確認雲端請求前，請檢查服務供應商、模型與選取的內容。提示詞可能包含從附件中選取的文字。
- **金鑰留在作業系統:** API 金鑰在有支援的情況下進入作業系統的憑證儲存區，或只存在於當次工作階段。它們絕不會被寫進設定的 JSON。
- **雲端服務供應商保留什麼:** 依各家的條款與隱私政策處理;敏感內容的掃描是盡力而為，因此傳送前請先檢視文字。
- **本機模型:** 在你的機器上執行推論;模型權重分開下載、以固定的 SHA-256 驗證，並維持在各自的 Apache-2.0 條款之下。
- **資料存在本機:** 桌面的工作區資料存放在應用程式儲存空間(已驗證可跨重裝保存),網頁資料存放在此瀏覽器的儲存空間。沒有遙測，也沒有 CleanText Studio 帳號。

請閱讀[隱私](docs/PRIVACY.md)、[AI 資料處理](docs/AI_PRIVACY.md),以及 [API 設定](docs/API_CONFIGURATION.md)。

<!-- topic:architecture -->

## 架構

以下架構與測試紀錄適用於 [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0)。

桌面與網頁共用 React 和 TypeScript 介面。Tauri 2 桌面版透過 JSON Lines 呼叫 Python 引擎。瀏覽器的 Worker 執行編譯為 WebAssembly 的 Rust 表格剖析器，CLI 和 MCP 伺服器則使用同一核心的原生程式庫。 [Rust · WASM](docs/architecture/structure-core.md)

```mermaid
flowchart LR
    UI[React 工作區 UI<br/>TypeScript + Vite] --> SHELL{執行階段外殼}
    SHELL -->|桌面版| TAURI[Tauri 2 Rust 宿主]
    TAURI -->|JSON Lines| SIDECAR[Python 3.12 sidecar<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|網頁版| WORKERS[Web Workers<br/>瀏覽器端清理與轉換]
    SIDECAR --> MODELS[透過 llama.cpp 的本機模型<br/>附固定 SHA-256 驗證的 GGUF]
    SIDECAR --> CLOUD[BYOK 服務供應商<br/>OpenAI · DeepSeek · Anthropic · Gemini · 相容端點]
    CLI["cts / cts-mcp"] --> PY["Python"]
    PY --> NATIVE["cts-structure · Rust"]
    SIDECAR --> NATIVE
    WORKERS --> WASM["cts-structure · WebAssembly"]
```

```text
web/src/                 React UI, TypeScript workers, localization
web/src-tauri/           Rust/Tauri 2 desktop host
web/src-tauri/python/    JSON Lines bridge to the Python sidecar
src/cleantext_studio/    Python engine: cleaners, document, math, intelligence, llm
engine/                  Rust · cts-structure · WASM
evaluation/              deterministic Prompt Studio cases
```

舊版 PySide6 桌面應用程式(`python -m cleantext_studio.main`)是歷史上的 v2.x 應用程式，僅為核心回歸測試保留，並非 v3.5.0 出貨的桌面進入點。

<!-- topic:quality -->

## 品質與工程

[v3.5.0 · CI](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50100053589) · [Web](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50103973285) · [Windows](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-windows-installer-acceptance.json) · [macOS](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-macos-dmg-acceptance.json) · [Linux](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-linux-deb-acceptance.json)

- Python 3.12 · pytest · Vitest (77) · Playwright (Chromium, Firefox, WebKit, Mobile WebKit)
- 指令工坊(Prompt Studio)的確定性評估:152 個案例全數通過(`evaluation/intelligence_cases.json`)。這衡量的是規則化的行為，而不是真實模型的輸出品質。
- 十二份翻譯目錄、共 929 個鍵，並在 CI 中執行介面語言一致性、使用者可見字串稽核、凍結清理行為檢查，以及相依套件安全審查。
- 發行頁提供 Windows、macOS、Linux 安裝驗證記錄、各平台的建置資訊、SHA-256 校驗碼及網頁版軟體物料清單。

<!-- topic:faq -->

## 常見問題

**CleanText Studio 是免費的嗎?我需要帳號嗎?**

本專案以 MIT 授權釋出。無論網頁工作區或桌面版，都不需要 CleanText Studio 帳號。

**清理或轉換文字需要 AI 或 API 金鑰嗎?**

不需要。清理、轉換、預覽與確定性的提示詞組裝，在沒有模型或金鑰的情況下都能運作。

**不傳送任何文字到別處，我能在本機執行哪些功能?**

全部的清理與轉換、AI 寫作的編輯與審閱流程，以及在桌面版搭配已下載的 Qwen3.5 模型時的校對、潤飾、改寫與提示詞執行，都能把網路開關關著進行。

**支援哪些雲端服務供應商?**

OpenAI、DeepSeek、Anthropic、Gemini,以及任何與 OpenAI 相容的端點，各自使用你自己的金鑰(BYOK)。本專案不提供金鑰，也不吸收供應商的費用。

**本機模型需要 GPU 嗎?**

在桌面版分別下載 Qwen3.5-2B 或 Qwen3.5-4B（GGUF）和 llama.cpp 執行階段。模型可在 CPU 上執行，設定頁會依硬體推薦合適的規格。

**我的檔案會被上傳嗎?**

不會。清理與轉換在兩種用戶端上都在本機執行。只有經過確認的 AI 請求，才會把選取的文字傳送到你設定的服務供應商。

**它能轉換 Word 檔案與公式嗎?**

兩個版本都能將支援的公式匯出為可編輯的 Word 公式。網頁版支援部分 OMML，遇到不支援的運算式時會保留文字並顯示警告。複雜的 Word 文件建議使用桌面版核對。

**為什麼匯出的 Word 文件看起來不一樣?**

Word 可能含有 Markdown 或轉換器無法呈現的排版與物件。請檢視診斷與格式說明，再到 DOCX 編輯器中檢查匯出結果。

**為什麼我的系統會警告安裝程式?**

Windows 套件未簽章，macOS 套件為 ad-hoc 簽章且未經公證。請從官方發行版下載、核對驗證碼，並依作業系統的指引處理，不要關閉防護機制。

**我該怎麼變更語言或主題，並取得更新?**

「設定與關於」提供主題(系統/淺色/深色)與十二種語言。桌面的更新檢查會遵循穩定版或 Beta 版管道，並連結對應的資產與其驗證碼。

<!-- topic:contribute -->

## 貢獻

你不需要寫程式也能幫忙。試用一個工作流程、分享一個真實的使用案例、回報一個可重現的問題，或指出一處讀起來不自然的翻譯 —— 文件與在地化也都是貢獻。

1. 先查看[現有的議題](https://github.com/SiriZhao/CleanText-Studio/issues)與合併請求，較大的變更請先討論。
2. 遇到錯誤時，請在[錯誤回報](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml)中附上應用程式版本、作業系統、重現步驟，以及預期與實際的結果。
3. 翻譯的改進遵循[翻譯指南](docs/TRANSLATION_GUIDE.md)與[詞彙表](docs/TRANSLATION_GLOSSARY.md)，產品名稱、格式、指令與 URL 請保持不變。
4. 歡迎依照[貢獻指南](CONTRIBUTING.md)修訂文件、翻譯與範例。

不要把私密文件、API 金鑰、個人資訊或未經遮罩的記錄貼到公開的 issues。安全性漏洞請透過 [SECURITY.md](SECURITY.md) 私下回報。給專案一顆 [GitHub 星](https://github.com/SiriZhao/CleanText-Studio)，能幫助其他人發現這個專案。

<!-- topic:developer -->

## 給開發者

> 請在 [v3.5.0 歷史原始碼](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0)中執行下方的建置指令。目前分支提供發行資訊、指南與範例，後續開發在另一個儲存庫進行。既有的 MIT 授權仍然有效。 [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)

出貨的桌面應用程式，是由 Tauri 2(Rust)託管 React/TypeScript 的工作區，並透過 JSON Lines 連線到一個 Python 3.12 的 sidecar。Node.js 24.14.0 與 Rust stable 都由 CI 釘選。

網頁開發，從 `web/` 目錄開始:

```bash
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # Vite 開發伺服器，web 模式
npm run typecheck && npm test && npm run build
npx playwright install chromium firefox webkit
npm run e2e        # Playwright,Chromium/Firefox/WebKit
```

桌面開發，先從 repository 根目錄開始，再到 `web/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,mcp]" -c requirements.lock -c requirements-mcp.lock
cd web
rustup target add wasm32-unknown-unknown
npm ci
python src-tauri/build_sidecar.py   # 依你的作業系統進行原生建置
npm run tauri:dev                    # 執行桌面應用程式
npm run tauri:build                  # 打包安裝程式
```

Windows 桌面建置使用 WebView2 與 MSVC;安裝程式需要 Inno Setup。核心檢查為 `ruff check .`、`mypy src`、`python -m pytest`;CI 另加了在地化、凍結清理、轉換迴歸、相依安全與平台打包等閘門。舊版 PySide6 應用程式(`python -m cleantext_studio.main`)仍可作為 v2.x 的核心迴歸測試用途，並非 v3.5.0 的產品進入點。

<!-- topic:limitations -->

## 已知的限制

- 以結構為準的轉換無法保證無損或像素級相同的往返;請檢視診斷，並在目標應用程式中開啟重要的匯出結果。
- 桌面的 `.doc` 轉換需要在本機安裝 LibreOffice。
- 只有受支援的公式能解析成可編輯的 Word 公式;格式錯誤或不支援的運算式需要人工檢視。
- 雲端請求取決於你的服務供應商的可用性、條款與收費。
- Windows 套件未簽章;macOS 套件為 ad-hoc 簽章且未經公證。
- 確定性的指令工坊評估衡量的是規則化的行為，而不是真實模型的輸出品質。

<!-- topic:license -->

## 專案資訊

CleanText Studio 以 [MIT 授權](LICENSE) 發行。專案歷史見[變更紀錄](CHANGELOG.md),安全性通報見[安全性政策](SECURITY.md),相依套件的出處見[轉貼許可](THIRD_PARTY_LICENSES.md)與[附註](THIRD_PARTY_NOTICES.md),已建置的發行見 [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases)。模型權重以 Apache-2.0 授權並另行下載。維護者:SiriZhao。我們歡迎聚焦的錯誤回報、文件改進與在地化貢獻。
