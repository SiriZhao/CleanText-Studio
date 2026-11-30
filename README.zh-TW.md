<p align="center">
  <img src="assets/icon.png" width="96" alt="CleanText Studio logo">
</p>

<h1 align="center">CleanText Studio</h1>

> **CleanText Studio v2.5.5 正式版** · [線上使用 Web 工作區](https://sirizhao.github.io/CleanText-Studio/) · [下載桌面安裝套件](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [本機執行說明](web/README.md)
>
> CleanText Studio 是為人類與 AI Agent 打造的開源文件與 Markdown 工作區。文字清理用於移除排版殘留，文件轉換用於保留 Markdown、TXT、DOCX，以及透過桌面版 LibreOffice 轉換的真實二進位 DOC 文件結構。


<p align="center"><strong>將雜亂的人工智慧產生和複製的文字轉換為乾淨、結構化、專業的文件。 </strong></p>

<p align="center">
  Windows、macOS、Linux 的隱私優先、本地優先的 AI 文字清理和文件格式化應用程式。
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
  <a href="#download"><strong>下載 Windows、macOS、Linux</strong></a> ·
  <a href="#quick-start">快速入門</a> ·
  <a href="#contributing">貢獻</a>
</p>

<div align="center">
  <img src="assets/screenshots/v2.5.5/locale-main-zh-TW.png" alt="CleanText Studio showing source text, cleanup controls, and a structured result" width="100%">
</div>

桌面版可從側欄切換文字清理和格式轉換，並保留目前的文件與結果。可在「設定」調整介面語言與主題，兩者預設跟隨系統，也會保留手動選擇。網頁版支援與桌面版相同的 12 種介面語言，可下載 UTF-8 TXT、Word DOCX 或結構化 Markdown。檔案只在瀏覽器內處理；Word 專用物件可能簡化，公式會以文字保留。

>  [v2.5.5 ? ????](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5).**正式版本：** v2.5.5 · **桌面版下載：** [GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · **Web 工作區：** [線上使用](https://sirizhao.github.io/CleanText-Studio/)

CleanText Studio 有助於將複製的頁面、筆記和人工智慧輔助草稿轉換為可編輯文檔，而無需扁平化其有用結構。它會清理簡報殘留物，恢復標題、清單、表格和支援的數學表達式，然後匯出經過修飾的 DOCX 或 UTF-8 TXT 檔案。

- **保持結構：** 恢復標題、引文、列表、表格、連結和段落，而不是將文件視為字元流。
- **保持公式可編輯：** 偵測支援的 LaTeX，導入支援的 Word OMML，並發出本機 Word OMML 方程式。
- **保持 DOCX 結構原生：** 透過規範樹開啟 Word 文檔，保留合併的表格單元格，並在不將來源扁平化回文字的情況下進行清理。
- **保持本地控制：** 設備上的基本清理、預覽和導出工作；可選的人工智慧細化是由用戶明確發起的。
- **保持循環檢視：** 在匯出之前檢查文字模式或預覽模式。

### v2.5.0 文件轉換

v2.5.0 正式版將文字清理與保留結構的文件轉換分開。Agent-ready Markdown 預設保留指令、程式碼區塊和路徑，不改寫內容，也不會將內容傳送到 AI 服務。Web 工作區在瀏覽器本機處理最大 20 MiB 的 Markdown、TXT 和 DOCX 檔案，可[線上使用](https://sirizhao.github.io/CleanText-Studio/)或參閱[本機執行說明](web/README.md)。二進位 DOC、完整清理及支援的 OMML 仍為桌面版功能。請參閱[轉換矩陣](docs/DOCUMENT_CONVERSION.md)。

## ✨ 特點

### AI 文字清理確保文件品質

CleanText Studio 是一款提高寫作效率和文件格式設定的工具。它可以從複製的文字和人工智慧輔助的文字中刪除不必要的格式殘留，同時保留含義。其目的是文件品質、結構恢復和導出。

- 刪除 Markdown 標記、強調殘留、水平線、複製的 HTML 片段、裝飾表情符號和碎片說明標籤。
- 使用緊湊、智慧部分或保留所有換行模式恢復自然段落。
- 選擇如何保留顯示文字、連結和獨立 URL。

### Markdown 清理

刪除僅表示的 Markdown，同時保留文件所需的內容：標題、強調含義、連結、程式碼和表格可以獨立處理，而不是透過破壞性的全域替換來處理。

### 段落細化

選擇簡短的原始碼包裝是否應成為緊湊的散文，在有意義的邊界上保持分隔，或保留每個段落分隔符號以供編輯審查。

## 文檔結構恢復引擎

v2.1.0 將受保護的清理輸出轉換為一種類型的 `DocumentTree`。
文字模式、文件預覽、結構報告和 DOCX 匯出消耗
同一棵樹，因此表格和公式不會被每個獨立地重新檢測
輸出路徑。- 标题和层次结构
- 有序和无序列表
- 引号和代码块
- Markdown 表和已清理的儲存格
- 段落、連結和來源感知內聯運行
- 穩定的節點 ID、來源範圍、驗證警告和明確回退元數據

對於本機 DOCX 輸入，來源適配器讀取段落、清單、超連結、
表格、合併儲存格、公式和正文順序直接放入規範中
樹。未編輯的 DOCX 文字在清理過程中保持結構感知；編輯
文字投影使來源樹無效並切換回正常狀態
文本恢复路径。 Word OMML 匯入到使用的相同公式 AST 中
預覽和 DOCX 導出，因此支援的方程式可以往返
`Formula AST -> OMML -> Formula AST` 而不被視為純文字。

合併表用行跨度、列跨度、合併錨點和
規範 AST 和預覽中的延續單元。 DOCX `w:gridSpan` 和
`w:vMerge`，加上 HTML `rowspan` 和 `colspan`，映射到該共享模型，並且是
在 Word 匯出期間恢復。

複雜的迴歸夾具包含 33 個標題、20 個 Markdown 表、160 個
資料行、1,221 個表格儲存格（包括標題）和 39 個公式節點。的
v2.1.0 奇偶校驗閘驗證相同的 20 個表格、180 個表格行、1,221 個儲存格和
產生的 DOCX 中有 39 個可編輯的 OMML 方程，支持零 LaTeX
殘留物。不受支援或格式錯誤的自訂表達式仍然可以審查，並且可以
報告； CleanText Studio 未聲明完整的 LaTeX 覆蓋範圍。

### 标题和列表

使用保存或歸化模式來保留有用的層次結構，而不會將意外的 Markdown 標記帶入專業文件中。

### 表格和引文

Markdown 表格單元獲得與普通散文相同的清理保護，並且引用/代碼塊保持不同的塊，而不是合併到周圍的文本中。

v2.1.0 新增了規範的合併單元支援。預覽使用真實的行/列跨度，
和 DOCX 導出從同一棵樹寫入水平和垂直合併。
HTML 合併表被接受為輸入並轉換為相同的規範
代表。

### 高级公式支持

公式處理是故意結構化的，而不是顯示文字替換的集合。

- 偵測散文、清單和表格儲存格中的 `$...$`、`$$...$$`、`\(...\)`、`\[...]` 和有界裸公式候選。
- 將安全性的 LaTeX 子集解析為預覽和 DOCX 匯出共享的一個 AST。
- 支援分數、索引根、腳本、分隔符號、重音、常見樣式、希臘符號、函數、積分、總和、乘積、限制和支援的矩陣。
- 將支援的公式匯出為可編輯的 Word OMML 而不是可見的 LaTeX 來源。
- 將支援的 Word OMML 匯入公式 AST，而不是因文字扁平化而失去本機方程式。

**检测边界。 **

在普通清理之前，候選配方受到保護。偵測器會拒絕明顯的 URL、Windows 路徑、類似代碼的文字和類似貨幣的美元值，以避免將普通文字轉換為方程式。

**公式标准化。 **

空格和明顯的分隔符號問題可以在受保護的公式運行中標準化。內嵌公式周圍的來源文字保留普通文字並保留其標點符號。

**Word OMML.**

支援的公式成為本機 Office Math 元素，例如分數、根、腳本、重音符號、分隔符號、矩陣和 n 元運算符。它們旨在在 Word 中保持可編輯狀態。

**OMML 導入。 **當 DOCX 已包含本機 Office Math 時，適配器會保留公式
邊界並將支援的結構解析為共享 AST。不支援
OMML 在文字投影中保持可見，並標有警告，並且永遠不會
默默地被一個偏方程式取代。

### 匯出和審核

|能力|你得到什麼 |
| --- | --- |
| **DOCX 匯出** |原生 Word 標題、清單、表格和支援的可編輯方程式。 |
| **TXT 匯出** |乾淨的 UTF-8 文字傳遞，沒有豐富的文檔物件。 |
| **Markdown 輸入** |清理 Markdown/MD 來源，同時保留有意義的結構。 |
| **文字與預覽模式** |匯出前檢視規範化文字或面向文件的預覽。 |

### DOCX 匯出

當收件者需要包含標題、清單、本機表格和支援的方程式的可編輯文件時，請使用 DOCX。導出器報告結構限制，而不是默默地壓平已識別的物件。

### TXT 匯出

使用 TXT 進行便攜式 UTF-8 切換。它保留規範化的文字語義，但故意無法對本機 Word 表或 OMML 物件進行編碼。

**交付前預覽。 **

預覽模式渲染匯出時所使用的相同區塊和公式模型。它是一個審查介面，而不是一個單獨的重寫引擎。

### 隱私第一

- 基本清理、預覽和 DOCX/TXT 匯出在本地執行。
- 文字不會因為貼上、清理、預覽或匯出而上傳。
- AI 增強是可選的，並使用您選擇的提供者、端點、模型和 API 金鑰。
- API 鍵永遠不會包含在匯出的文件配置中。

**本地處理。 **

本地清理不需要帳戶。該應用程式沒有共享公鑰，並且不會在普通貼上、預覽、清理或匯出過程中上傳文件。

**使用者擁有的人工智慧存取權限。 **

當使用人工智慧細化時，選定的提供者僅接收用戶發起的請求所需的材料。提供者條款和您組織的共享政策仍然適用。

## 截圖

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

所有螢幕截圖均來自真實的 Qt 應用程序，其中包含公共範例內容。它們不包含 API 金鑰、私人路徑、瀏覽器視窗或產生的模型。

<a id="download"></a>

## 下載 Windows、macOS、Linux

CleanText Studio v2.5.5 提供 Windows x64、macOS arm64 和 Linux x86_64 軟體包。請在 [v2.5.5 GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) 下載檔案、查看發行說明並核對 SHA256 校驗和。

**[最新版本](https://github.com/SiriZhao/CleanText-Studio/releases/latest)**

|套餐 |最適合 |筆記|
| --- | --- | --- |
| **Windows 安裝程式** |日常使用|每使用者安裝、開始功能表項目和解除安裝支援。 |
| **便攜式 ZIP** |一個獨立的資料夾 |先解壓縮，然後執行可執行檔；無需單獨安裝 Python。 |
| **SHA256SUMS.txt** |下載驗證|安裝前比較您下載的軟體包。 |

> v2.5.5 為正式穩定版。請從 GitHub Release 下載對應平台的軟體包，並使用其中的 SHA256SUMS.txt 驗證。

### 安裝程式

當您需要正常的 Windows 整合、開始功能表項目以及透過 Windows 卸載時，請選擇安裝程式。

### 隨身版當您需要一個獨立的資料夾時，請選擇便攜式 ZIP。將其解壓縮到可寫入位置並將解壓縮的檔案保存在一起。


已發布的版本檔名：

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

### 驗證下載

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-Windows-x64-Setup.exe -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

## 快速開始

1. **貼上或開啟文字。 ** 新增複製的文字、Markdown、TXT 或支援的文件。
2. **選擇清理規則。 ** 選擇預設，然後調整 Markdown、連結、段落、標題/清單、表格和公式選項。
3. **處理和檢查。 ** 點選**清理**，在文字和預覽模式之間切換，並檢查結果。
4. **導出。 ** 選擇 Word 用於復原的文件結構，或選擇 TXT 用於便攜式規範化文字檔案。

### 導入文本

直接貼上到來源面板或開啟支援的文字/文件輸入。使用檔案、合約或出版資料時，請保留原始來源。

### 選擇規則

從預設開始，然後僅變更目前文件所需的設定。清潔選擇是穩定值而不是翻譯標籤。

### 查看輸出

使用文字模式檢查規範化文本，使用預覽模式在提交匯出之前檢查標題、清單、表格和公式。

## 一個簡短的前後範例

**輸入**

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

**結果**

```text
Research notes

Read the draft first.

• Keep the main conclusion
• Remove decorative labels

The table and supported formula remain structured in Preview and DOCX export.
```

## 表格、公式和 Word 匯出

Markdown 表成為結構化表塊。預覽模式顯示一個表格，DOCX 匯出寫入一個帶有標題行和內容感知寬度的本機 Word 表。

對於公式，CleanText Studio 會保護支援的數學，同時清理周圍的散文。 v2.1.0 特別改進了嵌入散文、列表和表格單元格中的表達式。意見動態迴歸將 172 個來源數學節點對應到 172 個預覽和 DOCX 節點，沒有刪除、重複、移動、失敗標記或受支援的原始 LaTeX 節點。

<div align="center">
  <img src="assets/screenshots/v2.5.5/web-conversion.png" alt="Browser conversion result" width="72%">
</div>

### 表格工作流程

在預覽模式下查看表格標題、儲存格和版面配置。 DOCX 結果是本機表，而不是貼上的 Markdown 分隔符號網格。

### 公式工作流程

將公式保留在文字上下文中。對於支援的語法，將 Word 方程式匯出為 OMML；對於未知的宏，請在交付前查看整個公式的後備警告。

## 可選的 AI 細化 (BYOK)

AI 細化是可選的。本機清理不需要帳戶、網路連線或 API 金鑰。當您有意使用 AI 最佳化時，您需要提供自己的提供者設定和 API 金鑰。 DeepSeek 和已安裝配置公開的其他提供者顯示在 AI 設定對話方塊中；在發送敏感資料之前查看所選提供者的資料條款。

### 提供者配置

提供者、端點、模型、API 樣式和密鑰儲存在應用程式中配置。技術 ID 獨立於本地化顯示標籤。

### 資料流

該應用程式不運行共享代理API。當您明確要求 AI 最佳化時，請求僅傳輸到您設定的提供者端點。

## 本地化和主題

桌面UI支援簡體中文、繁體中文、英文、日文、韓文、西班牙文、法文、德文、巴西葡萄牙文、俄文、阿拉伯文和印地文。語言變更在運行時發生並保留來源、結果、選擇和撤消狀態。阿拉伯語使用 RTL 佈局，而 URL、程式碼和技術值仍然可讀。

淺色和深色主題共享一個圓形組件系統。該項目不會重新分發 Apple PingFang 字體。

### 語言

檢查 12 個官方 UI 目錄的關鍵完整性和運行時文字一致性。歡迎社區對翻譯進行審查。

### 主題

淺色和深色調色板使用相同的卡片、焦點、複選框和滾動表面規則，因此視覺層次結構保持一致。

## 系統需求

- Windows / macOS / Linux
- 目前支援的 Windows、macOS 或 Linux 桌面環境
- 發布包沒有單獨的 Python 運行時
- 網路僅用於 GitHub 下載、外部連結或您明確提出的 AI 請求

Windows SmartScreen 可以警告新的未簽署或低信譽版本。從儲存庫發布頁面下載，驗證 SHA256 校驗和，並遵循您組織的安裝策略。

### 離線使用

安裝後本地清理、預覽或 DOCX/TXT 匯出不需要網路連線。

## 從原始碼運行

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\pip install -e ".[dev]"
$env:PYTHONPATH = "src"
.\.venv\Scripts\python -m cleantext_studio.main
```

### 開發環境

使用 Python 3.12 和開發附加功能。此專案的所有平台工具由 CI 在真實的 Windows、macOS 和 Linux 運行器上執行。

## 測試和構建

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

此建置寫入可移植和安裝程式工件、校驗和、SBOM 以及
`dist/` 的發行說明。有意不提交建置輸出。

### 質量門

Ruff、mypy、pytest、包覆蓋門、翻譯檢查、
使用者可見的字串審核、依賴性審核、螢幕截圖檢查以及
清潔防凍裝置在本地和 CI 中運作。影響穩定的變化
清理輸出必須解釋並測試相容性影響。

## 專案架構

```text
src/cleantext_studio/
├── cleaners/    stable cleanup pipeline and document blocks
├── math/        detection, parsing, preview, and Word OMML rendering
├── exporters/   DOCX and TXT export
├── i18n/        runtime locale service and catalogs
├── ui/          themes, cards, and desktop widgets
└── llm/         optional user-configured AI providers
```

### 表示層

桌面UI、主題系統和i18n服務提供穩定的資料和訊息ID。切換語言或主題不應重新執行清理或變更文件狀態。

### 核心層

清理器、公式解析、表格處理和導出器使用結構化文件區塊。這種分離可以防止 UI 工作默默地改變內容語義。

## 路線圖

### v1.5 — 已完成

- 運行時多語言使用者介面
- 配方檢測和Word OMML導出
- 原生 Word 表、DOCX 匯出和 Windows 打包

### 未來探索

- Linux 支援
- macOS 支持
- 插件系統
- 更多可選的AI提供商

路線圖專案不是承諾或目前發布的平台。

### 社區優先事項

高品質的錯誤報告、翻譯審查、文件改進和可複製的導出裝置都是特別有用的貢獻。

## 已知限制

- 未知的自訂 LaTeX 巨集可能需要可讀的整個公式後備，而不是本機 Word 方程式。
- DOCX 匯入保留受支援的結構、合併的儲存格和 OMML，但它無法保留每個原始 Word 佈局、嵌入物件、頁面設定或樣式。
- 不受支援的 Word OMML 仍然可見且可審查，但它不會默默地轉換為猜測的公式。
- TXT 無法攜帶本機 Word 表或可編輯方程式。
- 支援 Markdown、TXT 和 DOCX 格式互轉。二進位 DOC 輸入僅桌面版支援，且需要本機 LibreOffice；Web 端支援最大 20 MiB 的 Markdown、TXT 和 DOCX 檔案。
- Windows x64 安裝套件未簽章。macOS arm64 ZIP 未簽章且未經公證，首次開啟時系統可能要求確認。

## 常見問題解答

**我需要在線嗎？ ** 不需要。本地清理、預覽和本地導出可以離線工作。只有當您選擇的操作（例如 AI 優化或開啟外部連結）時才需要聯網。

### 我的文字會自動上傳嗎？

**我的文檔會被上傳嗎？ ** 不適用於正常的本地處理。只有當您透過自己的提供者明確呼叫 AI 最佳化時，才會發生第三方請求。

### 是否需要 API 密鑰？

**我需要 API 密鑰嗎？ ** 不需要。只有可選的 AI 優化才需要密鑰。

### 支援哪些文件？

**為什麼建議使用 Word 匯出？ ** DOCX 比 TXT 更忠實地保留恢復的層次結構、本機表和支援的可編輯方程式。

### 方程式可以編輯嗎？

**公式是否可編輯？ ** 支援的公式匯出為 Word OMML 方程式。在發布文件之前檢查未知的自訂巨集。

### 如何切換語言或主題？

使用桌面 UI 中的語言和主題控制項。運行時切換保留目前文件和清理選擇。

### 我怎麼能做出貢獻？

**如何回報問題？ ** 使用問題模板並包含最小的非敏感範例以及預期結果。

## 貢獻

歡迎貢獻：錯誤報告、重點修復、測試、文件、翻譯和平台研究。在開啟拉取請求之前閱讀 [CONTRIBUTING.md](CONTRIBUTING.md)，在報告漏洞之前閱讀 [SECURITY.md](SECURITY.md)。

如果 CleanText Studio 可以節省您的時間，**星** 可以幫助其他開發人員發現它並支援持續維護。 ⭐

## 展示和發布資料

- [為什麼 CleanText Studio？ ](docs/showcase.md)
- [GitHub 啟動副本](docs/launch/github-launch.md)
- [開源啟動套件](docs/launch/README.md)
- [翻譯字彙表](docs/TRANSLATION_GLOSSARY.md)

## 許可證

CleanText Studio 可在 [MIT License]（許可證）下使用。請參閱 [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) 以了解依賴項和字體聲明。

> 歡迎社群協助校閱本 README 的中文表述。
