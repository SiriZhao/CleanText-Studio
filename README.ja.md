<p align="center">
  <img src="assets/icon.png" width="96" alt="CleanText Studio logo">
</p>

<h1 align="center">CleanText Studio</h1>

> **CleanText Studio v2.5.5 正式版** · [Web ワークスペースをオンラインで利用](https://sirizhao.github.io/CleanText-Studio/) · [デスクトップ版をダウンロード](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [ローカル実行手順](web/README.md)
>
> CleanText Studio は、人と AI Agent のためのオープンソース文書・Markdown ワークスペースです。テキストクリーニングでは書式の残りを取り除き、文書変換では Markdown、TXT、DOCX と、デスクトップ版の LibreOffice で変換する実際のバイナリ DOC の構造を保持します。


<p align="center"><strong>AI によって生成およびコピーされた乱雑なテキストを、きれいで構造化されたプロフェッショナルなドキュメントに変換します。</strong></p>

<p align="center">
  Windows、macOS、Linux 用のプライバシー優先、ローカル優先の AI テキスト クリーンアップおよびドキュメント フォーマット アプリケーション。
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
  <a href="#download"><strong>Windows</strong></a> のダウンロード ·
  <a href="#quick-start">クイックスタート</a> ·
  <a href="#contributing">貢献</a>
</p>

<div align="center">
  <img src="assets/screenshots/v2.5.5/locale-main-ja.png" alt="CleanText Studio showing source text, cleanup controls, and a structured result" width="100%">
</div>

デスクトップ版では、サイドバーからテキスト整形と形式変換を切り替えても、文書と結果が保持されます。「設定」の表示言語とテーマは既定でシステムに従い、手動で選んだ項目も保存されます。Web 版は同じ 12 言語に対応し、UTF-8 TXT、Word DOCX、構造付き Markdown をダウンロードできます。ファイルはブラウザー内で処理されます。Word 固有の要素は簡略化される場合があり、数式は文字列で保持されます。

>  [v2.5.5 ? ?????](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5).**正式リリース:** v2.5.5 · **デスクトップ版ダウンロード:** [GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · **Web ワークスペース:** [オンラインで利用](https://sirizhao.github.io/CleanText-Studio/)

CleanText Studio は、コピーしたページ、メモ、AI 支援の下書きを、有用な構造をフラットにすることなく編集可能なドキュメントに変換するのに役立ちます。プレゼンテーションの残留物をクリーンアップし、見出し、リスト、表、サポートされている数式を回復し、洗練された DOCX または UTF-8 TXT ファイルをエクスポートします。

- **構造を維持:** 文書を文字ストリームとして扱うのではなく、見出し、引用、リスト、表、リンク、段落を復元します。
- **数式を編集可能な状態に保つ:** サポートされている LaTeX を検出し、サポートされている Word OMML をインポートし、ネイティブ Word OMML 数式を出力します。
- **DOCX 構造をネイティブに維持します:** 正規ツリーを通じて Word ドキュメントを開き、結合されたテーブル セルを保持し、ソースをテキストに平坦化せずにクリーンアップします。
- **制御をローカルに保つ:** 基本的なクリーンアップ、プレビュー、エクスポートはデバイス上で動作します。オプションの AI 改良は明示的にユーザーによって開始されます。
- **常にレビューを続ける:** エクスポートする前にテキスト モードまたはプレビュー モードを検査します。

### v2.5.0 のドキュメント変換

v2.5.0 正式版では、テキストクリーニングと構造を保持するドキュメント変換を分けています。Agent-ready Markdown プリセットは、内容を書き換えたり AI サービスへ送信したりせず、指示、コードブロック、パスを保持します。Web ワークスペースはブラウザー内で最大 20 MiB の Markdown、TXT、DOCX をローカル処理します。[オンライン版](https://sirizhao.github.io/CleanText-Studio/)または[ローカル実行手順](web/README.md)をご利用ください。バイナリ DOC、完全なクリーニング、対応する OMML はデスクトップ版の機能です。[変換表](docs/DOCUMENT_CONVERSION.md)をご覧ください。

## ✨ 特徴

### AI によるテキストのクリーンアップによる文書品質の向上

CleanText Studio は、執筆の生産性を向上させ、ドキュメントをフォーマットするツールです。意味を維持しながら、コピーされた AI 支援テキストから不要な書式設定の残留物を削除します。その目的は、文書の品質、構造の回復、およびエクスポートです。

- Markdown マーカー、強調残留物、水平罫線、コピーされた HTML フラグメント、装飾絵文字、フラグメント化された指示ラベルを削除します。
- コンパクト、スマートセクション、またはすべての改行モードを使用して自然な段落を復元します。
- 表示テキスト、リンク、スタンドアロン URL をどのように保持するかを選択します。

### Markdown クリーンアップ

ドキュメントに必要なコンテンツを保持しながら、プレゼンテーションのみの Markdown を削除します。見出し、強調の意味、リンク、コード、表は、破壊的なグローバル置換ではなく、独立して処理できます。

### 段落の絞り込み

短いソースラップをコンパクトな散文にするか、意味のある境界で区切ったままにするか、編集レビューのためにすべての段落区切りを保持するかを選択します。

## 文書構造回復エンジン

v2.1.0 は、クリーニングの保護された出力を 1 つの型付き `DocumentTree` に変換します。
テキスト モード、ドキュメント プレビュー、構造レポート、DOCX エクスポートはこれを消費します。
同じツリーなので、テーブルと式がそれぞれ独立して再検出されることはありません。
出力パス。- 見出しと階層
- 順序付きリストと順序なしリスト
- 引用符とコードブロック
- Markdown テーブルとクリーンなセル
- 段落、リンク、ソースを意識したインライン実行
- 安定したノード ID、ソース範囲、検証警告、および明示的なフォールバック メタデータ

ネイティブ DOCX 入力の場合、ソース アダプターは段落、リスト、ハイパーリンク、
テーブル、結合されたセル、数式、本文の順序を正規に直接変換します。
木。未編集の DOCX テキストは、クリーニング中に構造を認識したままになります。編集する
テキスト投影によりソース ツリーが無効になり、通常の状態に戻ります。
テキスト回復パス。 Word OMML は、で使用されるのと同じ式 AST にインポートされます。
プレビューと DOCX エクスポートにより、サポートされている方程式をラウンドトリップできます。
`Formula AST -> OMML -> Formula AST` はプレーンテキストとして扱われません。

結合されたテーブルは、行範囲、列範囲、結合アンカー、および
正規の AST とプレビューの両方の継続セル。 DOCX `w:gridSpan` および
`w:vMerge` と HTML `rowspan` および `colspan` は、その共有モデルにマップされ、
Word エクスポート中に復元されました。

複雑な回帰フィクスチャには、33 個の見出し、20 個の Markdown テーブル、160 個のテーブルが含まれています
データ行、ヘッダーを含む 1,221 個のテーブル セル、および 39 個の数式ノード。の
v2.1.0 パリティ ゲートは、同じ 20 テーブル、180 テーブル行、1,221 セル、および
生成された DOCX 内の 39 個の編集可能な OMML 方程式 (サポートされている LaTeX はゼロ)
残留物。サポートされていないカスタム式または不正な形式のカスタム式は引き続きレビュー可能であり、
報告されました。 CleanText Studio は、LaTeX を完全にカバーしているとは主張しません。

### 見出しとリスト

保存モードまたは帰化モードを使用すると、専門的な文書に誤って Markdown マーカーを持ち込むことなく、有用な階層を維持できます。

### 表と引用

Markdown 表のセルは、通常の散文と同じクリーンアップ保護を受け、引用/コード ブロックは周囲のテキストにマージされず、個別のブロックのままになります。

v2.1.0 では、正規の結合セルのサポートが追加されています。プレビューでは実際の行/列スパンが使用されます。
DOCX エクスポートは、同じツリーから水平マージと垂直マージを書き込みます。
HTML マージされたテーブルは入力として受け入れられ、同じ正規テーブルに変換されます。
表現。

### 高度な数式のサポート

数式の処理は、表示テキストの置換の集合ではなく、意図的に構造化されています。

- `$...$`、`$$...$$`、`\(...\)`、`\[...]`、および散文、リスト、および表のセル内の境界付きの裸の数式候補を検出します。
- 安全な LaTeX サブセットをプレビューと DOCX エクスポートで共有される 1 つの AST に解析します。
- 分数、インデックス付きルート、スクリプト、区切り文字、アクセント、一般的なスタイル、ギリシャ記号、関数、積分、合計、積、制限、およびサポートされている行列をサポートします。
- サポートされている数式を、表示可能な LaTeX ソースではなく、編集可能な Word OMML としてエクスポートします。
- テキストの平坦化によってネイティブの方程式が失われる代わりに、サポートされている Word OMML を数式 AST にインポートします。

**検出境界。**

式の候補は、通常のクリーンアップの前に保護されます。検出器は、通常のテキストが数式に変換されることを避けるために、明白な URL、Windows パス、コードのようなテキスト、および通貨のようなドルの値を拒否します。

**数式の正規化。**

スペースや明らかな区切り文字の問題は、保護された式の実行内で正規化できます。インライン数式の周囲のソース テキストは通常​​のテキストのままで、句読点も保持されます。

**Word OMML.**

サポートされる数式は、分数、根、スクリプト、アクセント、区切り記号、行列、n 項演算子などのネイティブの Office Math 要素になります。これらは Word で編集可能な状態を維持するように設計されています。

**OMML インポート。**DOCX にネイティブの Office Math がすでに含まれている場合、アダプターは式を保持します。
境界を取得し、サポートされている構造を共有 AST に解析します。サポートされていません
OMML はテキスト プロジェクションに表示されたままになり、警告がマークされますが、決して表示されません。
暗黙的に部分方程式に置き換えられます。

### エクスポートとレビュー

|能力 |得られるもの |
| --- | --- |
| **DOCX エクスポート** |ネイティブの Word 見出し、リスト、表、およびサポートされている編集可能な数式。 |
| **TXT エクスポート** |リッチドキュメントオブジェクトを含まないクリーンな UTF-8 テキストハンドオフ。 |
| **Markdown 入力** |意味のある構造を維持しながら、Markdown/MD ソースをクリーンアップします。 |
| **テキスト モードとプレビュー モード** |エクスポートする前に、正規化されたテキストまたはドキュメント指向のプレビューを確認してください。 |

### DOCX エクスポート

受信者が見出し、リスト、ネイティブ テーブル、サポートされる数式を含む編集可能なドキュメントを必要とする場合は、DOCX を使用します。エクスポーターは、認識されたオブジェクトを黙ってフラット化するのではなく、構造上の制限を報告します。

### TXT エクスポート

ポータブルな UTF-8 ハンドオフには TXT を使用します。正規化されたテキストのセマンティクスは保持されますが、ネイティブの Word テーブルまたは OMML オブジェクトを意図的にエンコードできません。

**配信前にプレビューしてください。**

プレビュー モードでは、エクスポートで使用されるのと同じブロックと数式モデルがレンダリングされます。これはレビュー面であり、別個の書き換えエンジンではありません。

### プライバシーを第一に

- 基本的なクリーンアップ、プレビュー、DOCX/TXT エクスポートはローカルで実行されます。
- テキストは、単に貼り付け、クリーニング、プレビュー、またはエクスポートしただけではアップロードされません。
- AI 拡張はオプションであり、ユーザーが選択したプロバイダー、エンドポイント、モデル、および API キーを使用します。
- API キーは、エクスポートされたドキュメント構成には決して含まれません。

**ローカル処理**

ローカル クリーンアップにはアカウントは必要ありません。アプリケーションには共有公開キーがなく、通常の貼り付け、プレビュー、クリーニング、またはエクスポートの一部としてドキュメントをアップロードしません。

**ユーザー所有の AI アクセス。**

AI 改良が使用される場合、選択されたプロバイダーは、ユーザーが開始したリクエストに必要なマテリアルのみを受け取ります。プロバイダーの規約と組織の共有ポリシーが引き続き適用されます。

## スクリーンショット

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

すべてのスクリーンショットは、公開サンプル コンテンツを含む実際の Qt アプリケーションからキャプチャされたものです。これらには、API キー、プライベート パス、ブラウザ ウィンドウ、生成されたモックアップは含まれません。

<a id="download"></a>

## Windows、macOS、Linux をダウンロード

CleanText Studio v2.5.5 は Windows x64、macOS arm64、Linux x86_64 のパッケージを提供します。[v2.5.5 GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) からダウンロードし、リリースノートと SHA256 チェックサムをご確認ください。

**[最新リリース](https://github.com/SiriZhao/CleanText-Studio/releases/latest)**

|パッケージ |こんな方に最適 |メモ |
| --- | --- | --- |
| **Windows インストーラー** |日常使用 |ユーザーごとのインストール、スタート メニューのエントリ、およびアンインストールのサポート。 |
| **ポータブル ZIP** |自己完結型フォルダー |まず抽出してから、実行可能ファイルを実行します。 Python を個別にインストールする必要はありません。 |
| **SHA256SUMS.txt** |ダウンロードの検証 |インストールする前に、ダウンロードしたパッケージを比較してください。 |

> v2.5.5 は正式安定版です。GitHub Release から対象プラットフォームのパッケージをダウンロードし、同梱の SHA256SUMS.txt で検証してください。

### インストーラー

通常の <img src="assets/icon.png" width="96" alt="CleanText Studio logo"> 統合、[スタート] メニュー エントリ、および Windows によるアンインストールが必要な場合は、インストーラーを選択します。

### ポータブル版自己完結型のフォルダーが必要な場合は、ポータブル ZIP を選択してください。書き込み可能な場所に解凍し、解凍したファイルをまとめて保管します。


公開されたリリースのファイル名:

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

### ダウンロードを確認する

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-Windows-x64-Setup.exe -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

## クイックスタート

1. **テキストを貼り付けるか、開きます。** コピーしたテキスト、Markdown、TXT、またはサポートされているドキュメントを追加します。
2. **クリーンアップ ルールを選択します。** プリセットを選択し、Markdown、リンク、段落、見出し/リスト、表、および数式オプションを調整します。
3. **処理と確認。** [**クリーン**] をクリックし、テキスト モードとプレビュー モードを切り替えて、結果を検査します。
4. **エクスポート。** 復元された文書構造の場合は Word を、移植可能な正規化テキスト ファイルの場合は TXT を選択します。

### テキストをインポートする

ソース パネルに直接貼り付けるか、サポートされているテキスト/ドキュメント入力を開きます。アーカイブ、契約、または出版物を扱う場合は、元のソースを保持してください。

### ルールの選択

プリセットから始めて、現在のドキュメントに必要な設定のみを変更します。クリーニング選択は、翻訳されたラベルではなく、安定した値です。

### 出力を確認する

エクスポートをコミットする前に、テキスト モードを使用して正規化されたテキストを検査し、プレビュー モードを使用して見出し、リスト、表、および数式を検査します。

## 前後の短い例

**入力**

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

## テーブル、式、Word のエクスポート

Markdown テーブルは構造化テーブル ブロックになります。プレビュー モードではテーブルが表示され、DOCX エクスポートではヘッダー行とコンテンツを認識した幅を備えたネイティブ Word テーブルが書き込まれます。

数式の場合、CleanText Studio はサポートされている数学を保護し、周囲の散文は削除されます。 v2.1.0 では、特に散文、リスト、表のセルに埋め込まれた式が改善されています。オピニオンダイナミクス回帰は、172 個のソース数学ノードを 172 個のプレビュー ノードと DOCX ノードにマッピングします。ドロップ、複製、移動、障害マーカー、またはサポートされている raw-LaTeX ノードはありません。

<div align="center">
  <img src="assets/screenshots/v2.5.5/web-conversion.png" alt="Browser conversion result" width="72%">
</div>

### テーブルのワークフロー

プレビュー モードでテーブルのヘッダー、セル、レイアウトを確認します。 DOCX の結果は、貼り付けられた Markdown 区切りグリッドではなく、ネイティブ テーブルです。

### 数式ワークフロー

数式をテキストのコンテキスト内に保ちます。サポートされている構文については、Word 式を OMML としてエクスポートします。未知のマクロについては、配信前に式全体のフォールバック警告を確認してください。

## オプションの AI 改良 (BYOK)

AI の改良はオプションです。ローカル クリーンアップには、アカウント、ネットワーク接続、API キーは必要ありません。 AI 改良を意図的に使用する場合は、独自のプロバイダー構成と API キーを指定します。 DeepSeek およびインストールされた構成によって公開されるその他のプロバイダーが AI 設定ダイアログに表示されます。機密データを送信する前に、選択したプロバイダーのデータ規約を確認してください。

### プロバイダーの構成

プロバイダー、エンドポイント、モデル、API スタイル、およびキー ストレージはアプリケーションで構成されます。テクニカル ID は、ローカライズされた表示ラベルから独立したままになります。

### データフロー

アプリは共有プロキシ を操作しません。リクエストは、AI 改良を明示的にリクエストした場合に構成したプロバイダー エンドポイントにのみ送信されます。

## ローカリゼーションとテーマ

デスクトップ UI は、簡体字中国語、繁体字中国語、英語、日本語、韓国語、スペイン語、フランス語、ドイツ語、ブラジル系ポルトガル語、ロシア語、アラビア語、ヒンディー語をサポートしています。言語の変更は実行時に行われ、ソース、結果、選択内容、および元に戻す状態が保持されます。アラビア語では RTL レイアウトが使用されますが、URL、コード、技術値は読み取り可能なままです。

明るいテーマと暗いテーマは、丸いコンポーネント システムを共有します。このプロジェクトは Apple PingFang フォントを再配布しません。

### 言語

12 の公式 UI カタログで、キーの完全性と実行時のテキストの一貫性がチェックされます。コミュニティによる翻訳のレビューは歓迎です。

### テーマ

明るいパレットと暗いパレットは同じカード、フォーカス、チェックボックス、スクロール面のルールを使用するため、視覚的な階層の一貫性が保たれます。

## システム要件

- Windows / macOS / Linux
- 現在サポートされている Windows、macOS、Linux デスクトップ環境
- リリース パッケージ用の個別の Python ランタイムはありません
- GitHub ダウンロード、外部リンク、または明示的に行った AI リクエストの場合のみインターネット

Windows SmartScreen は、新しい署名のないビルドまたは評判の低いビルドについて警告することができます。リポジトリのリリース ページからダウンロードし、SHA256 チェックサムを確認し、組織のインストール ポリシーに従ってください。

### オフラインでの使用

インストール後のローカル クリーンアップ、プレビュー、DOCX/TXT エクスポートにはネットワーク接続は必要ありません。

## ソースから実行

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\pip install -e ".[dev]"
$env:PYTHONPATH = "src"
.\.venv\Scripts\python -m cleantext_studio.main
```

### 開発環境

Python 3.12 および開発エクストラを使用します。プロジェクトの全プラットフォーム ツールは、実際の Windows、macOS、Linux ランナー上の CI によって実行されます。

## テストとビルド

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

ビルドは、ポータブルおよびインストーラーのアーティファクト、チェックサム、SBOM、および
リリースノートは `dist/` に送信してください。ビルド出力は意図的にコミットされません。

### 高品質のゲート

Ruff、mypy、pytest、パッケージ カバレッジ ゲート、翻訳チェック、
ユーザーに表示される文字列の監査、依存関係の監査、スクリーンショットのチェック、
フリーズ ガードのクリーニングはローカルおよび CI で実行されます。安定版に影響を与える変更
クリーンアップ出力では、その互換性への影響を説明し、テストする必要があります。

## プロジェクトのアーキテクチャ

```text
src/cleantext_studio/
├── cleaners/    stable cleanup pipeline and document blocks
├── math/        detection, parsing, preview, and Word OMML rendering
├── exporters/   DOCX and TXT export
├── i18n/        runtime locale service and catalogs
├── ui/          themes, cards, and desktop widgets
└── llm/         optional user-configured AI providers
```

### プレゼンテーション層

デスクトップ UI、テーマ システム、および i18n サービスは、安定したデータとメッセージ ID をレンダリングします。言語やテーマを切り替えても、クリーンアップを再実行したり、ドキュメントの状態を変更したりしないでください。

### コア層

クリーナー、数式解析、テーブル処理、およびエクスポーターは、構造化ドキュメント ブロックを消費します。この分離により、UI 作業でコンテンツのセマンティクスがサイレントに変更されることがなくなります。

## ロードマップ

### v1.5 — 完了

- ランタイム多言語UI
- 数式の検出と Word OMML のエクスポート
- ネイティブ Word テーブル、DOCX エクスポート、および Windows パッケージ化

### 将来の探求

- Linuxのサポート
- macOSのサポート
- プラグインシステム
- オプションの AI プロバイダーの追加

ロードマップ項目は、約束や現在リリースされているプラットフォームではありません。

### コミュニティの優先事項

高品質のバグ レポート、翻訳レビュー、ドキュメントの改善、再現可能なエクスポート フィクスチャは、特に有益な貢献です。

## 既知の制限事項

- 不明なカスタム LaTeX マクロでは、ネイティブ Word 式の代わりに、読み取り可能な式全体のフォールバックが必要になる場合があります。
- DOCX インポートでは、サポートされている構造、結合されたセル、および OMML が保持されますが、元の Word レイアウト、埋め込みオブジェクト、ページ設定、またはスタイルをすべて保持することはできません。
- サポートされていない Word OMML は表示および確認可能なままですが、暗黙的に推測された式に変換されることはありません。
- TXT は、ネイティブの Word テーブルや編集可能な数式を保持できません。
- Markdown、TXT、DOCX の相互変換に対応しています。バイナリ DOC の入力はデスクトップ版のみで、ローカルの LibreOffice が必要です。Web 版は最大 20 MiB の Markdown、TXT、DOCX ファイルに対応します。
- Windows x64 パッケージは未署名です。macOS arm64 ZIP は未署名・未公証のため、初回起動時に OS の確認が必要な場合があります。

## よくある質問

**オンラインである必要がありますか?** いいえ。ローカル クリーンアップ、プレビュー、ローカル エクスポートはオフラインでも機能します。ネットワーキングは、AI の改良や外部リンクのオープンなど、選択したアクションにのみ必要です。

### 私のテキストは自動的にアップロードされますか?

**私のドキュメントはアップロードされますか?** 通常のローカル処理ではありません。サードパーティのリクエストは、独自のプロバイダーで AI 改良を明示的に呼び出した場合にのみ発生します。

### API キーは必要ですか?

**API キーが必要ですか?** いいえ。キーはオプションの AI 改良の場合にのみ必要です。

### どのドキュメントがサポートされていますか?

**Word エクスポートが推奨されるのはなぜですか?** DOCX は、復元された階層、ネイティブ テーブル、およびサポートされている編集可能な数式を TXT よりも忠実に保存します。

### 数式は編集可能ですか?

**数式は編集可能ですか?** サポートされている数式は、Word OMML 数式としてエクスポートされます。ドキュメントを公開する前に、不明なカスタム マクロを確認してください。

### 言語またはテーマを切り替えるにはどうすればよいですか?

デスクトップ UI で言語とテーマのコントロールを使用します。実行時の切り替えでは、現在のドキュメントとクリーンアップの選択が保持されます。

### どうすれば貢献できるでしょうか?

**問題を報告するにはどうすればよいですか?** 問題テンプレートを使用し、最小限の非機密サンプルと予想される結果を含めます。

## 貢献する

バグレポート、重点的な修正、テスト、ドキュメント、翻訳、プラットフォーム調査などの貢献を歓迎します。プル リクエストを開く前に [CONTRIBUTING.md](CONTRIBUTING.md) をお読みになり、脆弱性を報告する前に [SECURITY.md](SECURITY.md) をお読みください。

CleanText Studio によって時間を節約できる場合は、**スター** を付けると、他の開発者がそれを見つけやすくなり、継続的なメンテナンスがサポートされます。 ⭐

## ショーケースと発表資料

- [なぜ CleanText Studio なのか?](docs/showcase.md)
- [GitHub 起動コピー](docs/launch/github-launch.md)
- [オープンソース起動キット](docs/launch/README.md)
- [翻訳用語集](docs/TRANSLATION_GLOSSARY.md)

## ライセンス

CleanText Studio は [MIT License](LICENSE) に基づいて利用可能です。依存関係とフォントに関する注意事項については、[THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) を参照してください。

> この README の翻訳レビューへのコミュニティ参加を歓迎します。
