<p align="center"><img src="assets/logo/cleantext-studio.png" width="72" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>コピーした文章を整え、Markdown を編集可能な Word 文書に変換。AI の修正案も手元で一つずつ確認できます。</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI 状態"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="最新リリース"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-see%20LICENSE-blue.svg" alt="MIT ライセンス"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/"><strong>Web ワークスペースを開く</strong></a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>デスクトップ版をダウンロード</strong></a> · <a href="#クイックスタート">クイックスタート</a> · <a href="#cli--mcp">CLI &amp; MCP</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>安定版をダウンロード · v3.5.0</strong></a> · <a href="docs/README.md">ガイドと使用例</a> · <a href="docs/release/v3.5.1.en.md"><strong>v3.5.1 の予告</strong></a></p>

<!-- topic:product -->

チャットの回答を貼り付けるか、Markdown、TXT、DOCX ファイルを開きます。原文とプレビューを見比べ、見出しや表、数式を確認してからコピーまたは書き出しができます。整形と変換は端末内で完結し、アカウントも API キーもモデルも不要です。

![v3.5.0 のテキスト整形ワークスペース：元テキストと構造化ドキュメントプレビュー](assets/screenshots/current/v3-cleanup-light.png)

<!-- topic:toc -->

## このページの構成

[新機能](#v350-の新機能) · [区切り行が抜けた表で試す](#区切り行が抜けた表で試す) · [ワークスペース](#ワークスペース) · [製品ツアー](#製品ツアー) · [デスクトップと Web](#デスクトップと-web) · [ダウンロードとインストール](#ダウンロードとインストール) · [クイックスタート](#クイックスタート) · [CLI & MCP](#cli--mcp) · [プライバシー](#プライバシーとローカルファースト) · [アーキテクチャ](#アーキテクチャ) · [品質](#品質とエンジニアリング) · [FAQ](#よくある質問) · [コントリビュート](#コントリビュート) · [開発者向け](#開発者向け)

<!-- topic:whats-new -->

**[v3.5.1 の予告](docs/release/v3.5.1.en.md)** · Word に書き出す際に、単位付きの測定値を文中に残します。

## v3.5.0 の新機能

- 共通の Rust パーサーが一部の表で欠けた区切り行を復元し、コードや数式内の縦線を保持します。Word への変換では、結合セル、リンク、文字の書式をより忠実に保持します。
- **AI Writing** では片側の編集に集中したり、左右で変更を比べたりできます。**Prompt Studio** ではタスクとテンプレートを選び、必要なときに変数やチェック用のパネルを開きます。
- `cts` で一括変換でき、`cts-mcp` でローカルのクライアントに接続できます。どちらもデスクトップ版と同じ文書エンジンを使用します。

[v3.5.0 · EN](docs/release/v3.5.0.en.md) · [v3.5.0 · 中文](release-notes.md) · [変更履歴](CHANGELOG.md) · [ユーザーガイド (中文)](docs/USER_GUIDE.md)

<!-- topic:why -->

## 区切り行が抜けた表で試す

「ファイル変換」で [field-notes.md](evaluation/showcase/field-notes.md?plain=1) を開き、DOCX に変換して[サンプルの Word 文書](reports/showcase/automation/direct.docx?raw=1)と比べてください。表は 3 行 3 列で、コード `a|b` は一つのセルに収まります。表内の数式 2 個とその下の総和の式は Word で編集できます。

[Web · DOCX](reports/showcase/web-field-notes.docx?raw=1) · [Desktop · DOCX](reports/showcase/desktop/desktop.docx?raw=1) · [MCP · DOCX](reports/showcase/automation/agent.docx?raw=1) · [Markdown](reports/showcase/web-field-notes.md?plain=1)

<!-- topic:features -->

## ワークスペース

### テキスト整形

Markdown 記号、絵文字、分断されたアクションラベル、単独の URL、段落区切り、数式の扱いを細かく選択できます。元テキストと結果をテキスト表示または構造化プレビューで比較し、コピーあるいは TXT・Markdown・DOCX へ書き出します。`Ctrl + Enter` で実行。整形は決定論的で、AI サービスを必要としません。

### ファイル変換

どちらの版でも変換キューに最大 100 ファイルを追加できます。ファイルを切り替えても下書きは残ります。Markdown、TXT、DOCX の相互変換後にプレビューと警告を確認してください。旧形式の `.doc` にはデスクトップ版とローカルの LibreOffice が必要です。 [Markdown ↔ DOCX](docs/DOCUMENT_CONVERSION.md)

### AI ライティング（AI Writing）

- **ツール：** 校正、推敲、短縮、拡張、スタイル変換、翻訳、言語修正、カスタム指示。高度な設定ではツール別に強度、読者、目的、分量、出力構成を指定できます。
- **保護：** 見出し、列表、Markdown、表、固有名詞を固定でき、書き換えで構造が潰れるのを防ぎます。
- **選択優先：** *選択テキストを処理* を有効にすると強調部分だけを送信。リクエストプレビューでプロバイダー、モデル、サイズを確認してから送信します。
- **上書きせずレビュー：** 結果は別の結果ペインに表示され、比較ビューと Diff ビューで変更を 1 件ずつ承認または却下、元テキストへ適用、書き出しができます。
- **状態の維持：** ワークスペースを切り替えても下書きは保持され、フォーカスモードと共通の細い区切りバーが長時間の執筆を支えます。
- **Web とデスクトップ：** 編集・整理・書き出しはブラウザでも動作。モデル設定と推論はデスクトップの機能です。

### プロンプトスタジオ（Prompt Studio）

- **アセットライブラリ：** プロンプト、テンプレート、プロジェクト、プロフィール、ポリシー、テスト、ワークフローを検索、お気に入り、並び替え、インポート、アセットパック出力で管理。
- **構造化ビルド：** 目的から始めるとクイックビルダーが「目的」「手順」「要件」「受け入れ基準」のセクションを配置。13 種類の変数型がアセンブリ時にプレースホルダを埋めます。
- **9 カテゴリ、計 90 種類の組み込みテンプレート**

  コーディングエージェント (24) · 汎用 AI (8) · 詳細調査 (10) · 学術研究 (10) · マルチエージェント (10) · 画像作成 (8) · トークンとコンテキストの最適化 (7) · エージェントの設定とスキル (9) · カスタムテンプレート (4)。

  バグの再現手順や査読への回答を整理できます。Codex や Claude Code などに渡す指示を作成できますが、アプリがこれらのツールを呼び出したり操作したりすることはありません。
- **添付とコンテキスト：** テキストやファイルを行範囲や要約付きで添付し、プロジェクトコンテキストと合わせてモデルに入れる内容を精密に制御。
- **トークン予算：** 既定 8192。アセンブル中に推定値をセクション別に内訳表示し、超過時は段階的に警告。
- **品質ゲート：** 静的レビューが指摘を出しワンクリック修正も可能。アサーション（`contains:`、`json`、`maxLength:`）、テスト入力、温度、第 2 モデル比較で組み立て結果を検証。
- **バージョンと再利用：** リビジョン履歴はフィールド Diff と復元に対応。プロフィール、ポリシー、ワークフローノードでチームの約束事を資産化。
- **決定論的アセンブルは両クライアントで：** 組み立て、書き出し、アサーションは Web でもデスクトップでも動作。第 2 モデル比較とライブ推論はデスクトップ環境が必要です。

### 設定とモデル管理

- **外観：** システム追従/ライト/ダークのテーマ、12 の表示言語（アラビア語は RTL レイアウト）。
- **AI とモデル（デスクトップ）：** デスクトップ版では Qwen3.5-2B または Qwen3.5-4B（GGUF）と llama.cpp ランタイムを個別にダウンロードします。CPU で動作し、設定画面で端末に合ったモデルを確認できます。
- **プロバイダー（デスクトップ）：** OpenAI、DeepSeek、Anthropic、Gemini、OpenAI 互換エンドポイントを BYOK で設定し、キーは OS の資格情報ストアへ。
- デスクトップ版の AI 通信設定でモデルとランタイムのダウンロードやクラウドへの送信を管理します。更新確認には別の設定があります。
- **保存：** ワークスペースのバックアップ出力/読み込み、キャッシュ削除。
- **情報とアップデート：** バージョン、リリースノート、アップデートチャネル（stable/beta）、手動確認。

<!-- topic:showcase -->

## 製品ツアー

英語表示の Web 版の画面です。デスクトップ版も同じインターフェースを使用します。

| AI ライティング | プロンプトスタジオ |
| --- | --- |
| ![校正・推敲・短縮・拡張・書き換えツールを並べた AI Writing ワークスペース](assets/screenshots/current/v3-ai-writing.png) | ![Prompt Studio のタスクとセクション、保存したバージョン](assets/screenshots/current/v3-prompt-studio.png) |

| AI ライティングで段落を見直す | テキスト整形（ダークテーマ） |
| --- | --- |
| ![AI Writing で単語ごとの差分を確認して変更を選択](assets/screenshots/current/v3-ai-writing-dark.png) | ![ダークテーマのテキスト整形ワークスペース](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>その他の画面：ファイル変換、設定、モバイル、右から左へ</summary>

![元ファイルとドキュメントプレビューを表示するファイル変換ワークスペース](assets/screenshots/current/v3-conversion.png)

![外観と言語の選択肢を表示する設定ワークスペース](assets/screenshots/current/v3-settings.png)

![モデルの実行にはデスクトップ版が必要であることを示す Web 版の設定画面](assets/screenshots/current/v3-model-settings.png)

![CleanText Studio · v3.5.0](assets/screenshots/current/v3-about.png)

![スマートフォンのビューポートで表示した Web ワークスペース](assets/screenshots/current/v3-mobile.png)

![スマートフォン表示でのアラビア語 RTL インターフェース](assets/screenshots/current/v3-arabic-rtl.png)

</details>

<!-- topic:desktop -->

<!-- topic:web -->

## デスクトップと Web

| 機能 | デスクトップ | Web |
| --- | --- | --- |
| ルール制御とプレビュー付きテキスト整形 | 対応 | 対応 |
| Markdown・TXT・DOCX の入出力 | 対応 | 対応 |
| 旧来のバイナリ `.doc` | 対応（ローカル LibreOffice が必要） | 非対応 |
| 複数ファイル | ファイルキュー（100） | ファイルキュー（100） |
| ファイルごとのサイズ上限 | 20 MiB | 20 MiB |
| Word の表と結合セル | ネイティブの表と対応する結合 | 読み込み時に構造が正規化される場合あり |
| Word の数式 | 対応する OMML は書き出し後も編集可能 | 3.5 では OMML の一部に対応。未対応時はテキストと警告 |
| AI Writing の編集・下書き・Diff レビュー・出力 | 対応 | 対応 |
| AI Writing のモデル実行 | 対応（自分のモデルまたはプロバイダー） | 非対応 |
| Prompt Studio の作成と決定論的アセンブル | 対応 | 対応 |
| 第 2 モデルでのテスト、ライブ推論 | 対応 | 非対応 |
| ローカルモデルのダウンロードと管理 | 対応 | 非対応 |
| クラウドプロバイダー（BYOK）の設定 | 対応 | 非対応 |
| ワークスペースのデータ | アプリのローカル保存、再インストールを保持（検証済み） | このデバイスのブラウザ保存 |
| クリップボードとネイティブファイルダイアログ | 対応 | ブラウザの権限に従う |
| アップデート確認とチャネル | GitHub Releases · stable / beta | `version.json` |
| 言語とテーマ | 12 言語。ライト、ダーク、システム | 12 言語。ライト、ダーク、システム |

ブラウザーでは 1 ファイルあたり 20 MiB まで端末内で処理します。下書きの編集、差分の比較、プロンプトの組み立てができます。ローカルモデルの実行や確認後のクラウドへの送信にはデスクトップ版を使います。

<!-- topic:download -->

## ダウンロードとインストール

<!-- release:begin -->
**CleanText Studio 3.5.0** · [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [最新リリース](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

| プラットフォーム | アセット | インストール方法 |
| --- | --- | --- |
| Windows x64 | [`CleanText-Studio-v3.5.0-Windows-x64-Setup.exe`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Windows-x64-Setup.exe) | Setup を実行し、ユーザー単位または全ユーザーを選択。アンインストールは Windows の設定から |
| macOS Apple Silicon（arm64） | [`CleanText-Studio-v3.5.0-macOS-arm64.dmg`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-macOS-arm64.dmg) | DMG を開いてアプリをアプリケーションフォルダへドラッグ。削除すればアンインストール完了 |
| Linux x86_64（Ubuntu 24.04） | [`CleanText-Studio-v3.5.0-Linux-x86_64.deb`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Linux-x86_64.deb) | `sudo apt install ./CleanText-Studio-v3.5.0-Linux-x86_64.deb`。削除はパッケージマネージャーで |
| オフライン Web アーカイブ | [`CleanText-Studio-v3.5.0-Web.zip`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Web.zip) | ZIP を展開し、ローカル HTTP サーバーの `/CleanText-Studio/` で公開します。 |

**Python 3.12 · CLI & MCP**

[Windows x64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-win_amd64.whl) · [macOS 15+ arm64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-macosx_15_0_arm64.whl) · [Linux x86_64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-linux_x86_64.whl)

Windows パッケージは未署名です。macOS パッケージは ad-hoc 署名で公証（notarization）を受けていないため、システムが警告を表示する場合があります。ダウンロード元が公式リリースであることを確認し、チェックサムを検証してください。システムの保護機能は無効にしないでください。初回起動時は、モデルのダウンロードやクラウドプロバイダーの利用を予定する場合に限りネットワークアクセスを許可してください。

同一リリースの [`SHA256SUMS.txt`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/SHA256SUMS.txt) で完全性を確認できます。Windows PowerShell の例：

```powershell
Get-FileHash .\CleanText-Studio-v3.5.0-Windows-x64-Setup.exe -Algorithm SHA256
```

ハッシュは公開されたチェックサムとの一致を確認するもので、コード署名ではありません。[リリースとビルドのガイド](docs/RELEASE.md)を参照してください。

<!-- topic:getting-started -->

## クイックスタート

### ブラウザで試す

1. [CleanText Studio の Web ワークスペース](https://sirizhao.github.io/CleanText-Studio/)を開きます。アカウントも API キーも不要です。
2. サイドバーで**テキスト整形**または**ファイル変換**を選びます。
3. テキストを貼り付けるか、20 MiB までの Markdown・TXT・DOCX ファイルを開きます。
4. **クリーニング開始**または**文書を変換**を押し、プレビューと診断を確認してからコピーまたはダウンロードします。

太字は実際の画面表示ラベルです。アプリは 12 の言語に対応しています。

### AI ツールからコピーしたテキストを整える

**テキスト整形**を開いて下書きを貼り付け、出所に合ったルールを選んで整形を実行します。プレビューで見出し、列表、URL、数式を確認してからコピーまたは書き出します。書き出し内容を検証するまで原本は残してください。

### Markdown を編集可能な Word ファイルにする

**ファイル変換**で `.md` を追加し、出力先を DOCX にして構造プリセットを選び、変換を実行します。サマリーと警告を確認してから書き出し、Word で開きます。表や数式が簡略化された場合は診断情報が報告します。

### AI ライティングで段落を見直す

段落を選んで AI Writing に送ります。ブラウザーでは原文を複製して修正し、デスクトップ版ではモデルによる校正も選べます。差分表示で採用する変更だけを選び、原文に反映します。

### Prompt Studio でプロンプトを作る

タスクを入力し、テンプレートを選んでプロンプトを作成します。組み立てた全文をプレビューし、静的チェックを実行します。`Ctrl+S` または `⌘S` で保存すると、履歴から比較や復元ができます。

### エージェント用の作業コンテキストを整える

ファイル変換の**AI エージェント向け Markdown**（Agent-ready）プリセットを使うと、番号付き手順を再構成しつつコードフェンス、パス、指示文を保持したまま出力できます。このプリセットは決定論的で、エージェントを呼び出したり制御したりはしません。

### モデルを設定する（デスクトップ）

**設定と情報 → AI とモデル**でローカルの Qwen3.5 モデルをダウンロードするか（利用環境を考慮した推奨付き）、**プロバイダー**で自分の OpenAI・DeepSeek・Anthropic・Gemini・OpenAI 互換キーを追加してください。ネットワークスイッチは両方を一括して制御します。

### CLI & MCP

Python 3.12 の仮想環境に OS に合った wheel をインストールします。ローカルサーバーには `mcp` オプションを追加します。デスクトップ版のインストーラーはこれらのコマンドを PATH に追加しません。リポジトリのルートで未使用の出力ファイル名を指定して実行してください。

```sh
cts inspect evaluation/showcase/field-notes.md
cts convert evaluation/showcase/field-notes.md -o notes.docx
cts inspect notes.docx
```

[`cts` · `cts-mcp`](docs/AUTOMATION.md) · [`field-notes.md`](evaluation/showcase/field-notes.md) · [`showcase_automation.py`](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/scripts/showcase_automation.py)

<!-- topic:scenarios -->

## どんな人に向いているか

| このような方に | よくある作業 | 次の一手 |
| --- | --- | --- |
| ドキュメントツールが初めて | コピー由来の崩れた改行を除去 | 貼り付け → プレビュー確認 → 検証済みの結果をコピー |
| 学生 | 授業ノートや教材を整理 | 見出しと列表を保ったまま編集可能な DOCX に出力 |
| 研究者 | 対応する数式や表を Word へ移動 | デスクトップで変換し、数式・表の診断を確認 |
| オフィスワーク | 会議メモや報告書を清掃 | TXT・Markdown・DOCX を開き、構造を確認して出力 |
| 執筆・出版 | 下書きを主要フォーマット間で行き来 | 共有前にドキュメントプレビューで比較 |
| AI を使った編集 | パラグラフの校正や書き換えを安全に | Diff を見て変更を選択的に承認 |
| プロンプト設計 | 再利用可能なタスクプロンプトを作成・検証 | 納品前に静的レビューとアサーションを実行 |
| コーディングエージェント利用 | タスク指示とプロジェクトコンテキストの準備 | エージェント向け Markdown を出力し、コードとパスを確認 |
| ソフトウェア開発 | 仕様書やリポジトリメモの整備 | 見出し・リンク・列表・コードブロックを読みやすく維持 |
| ローカルモデル運用 | テキストを外に出さずに校正 | モデルとランタイムのダウンロード後に Qwen3.5 をオフラインで使う |

<!-- topic:conversion -->

## フォーマットマトリクス

対応する各ソースは、示したクライアントで列挙先のフォーマットに変換できます。バイナリ `.doc` は旧来の Word フォーマットであり、DOCX の別名ではありません。

| ソース | デスクトップの出力先 | Web の出力先 | 備考 |
| --- | --- | --- | --- |
| Markdown | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 構造化プレビューと書き出しのためにパース |
| TXT | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 構造認識は内容とプリセットに依存 |
| DOCX | Markdown、TXT、DOCX | Markdown、TXT、DOCX | ブラウザ読み込みでは Word 固有オブジェクトが簡略化される場合あり |
| バイナリ `.doc` | ローカル LibreOffice 経由で Markdown、TXT、DOCX | 非対応 | 別途ローカルな LibreOffice のインストールが必要 |

デスクトップ変換は構造化ドキュメントツリーを用います。ネイティブ表、対応する結合セル、認識した数式を保持できますが、ヘッダー、フッター、テキストボックス、コメント、フィールド、脚注、画像、複雑な表レイアウト、非対応の数式は往復で失われる可能性があります。どのフォーマットの組み合わせもピクセル同一の変換を保証しません。

<!-- topic:examples -->

## 動作例

決定論的なエージェント向けプリセットは、認識できる番号付き手順を意味を変えずに再構成します。

```text
1. プロジェクトの目的
対象読者と範囲を記述する。
2. 制約
ソースファイルは変更しない。
```

```markdown
# プロジェクトの目的
対象読者と範囲を記述する。
## 制約
ソースファイルは変更しない。
```

Prompt Studio では、*バグを修正*テンプレートが目的・手順・要件・受け入れ基準を変数から組み立て、選択したコード範囲を添付し、予算に対するトークン見積もりを報告し、`contains:再現手順` のようなアサーションを納品前に実行します。

<!-- topic:privacy -->

## プライバシーとローカルファースト

- **既定はデバイス内で完結：** 整形、構造化プレビュー、変換、決定論的なプロンプト組み立て、静的レビュー、書き出しにアカウント、キー、ネットワークは不要です。
- **ブラウザはファイルをブラウザに置いたまま処理します：** Web ワーカーは選択したファイルをローカルで扱い、ワークフローはコンテンツをアップロードしません。ただしホスト済みページの読み込みは引き続きそのホストへ接続します。
- クラウドに送信する前に、プロバイダー、モデル、対象の文章を確認してください。プロンプトには添付ファイルから選択した部分が含まれることもあります。
- **キーは OS に保持：** API キーは対応環境では OS の資格情報ストアへ、それ以外ではセッション内のみ。設定 JSON に書き込むことはありません。
- **クラウドプロバイダー側の保持**はその利用規約とプライバシーポリシーに従います。機微コンテンツの検査はベストエフォートなので、送信前に自身の目で確認してください。
- **ローカルモデル**の推論はあなたのマシン上で実行。重みは個別にダウンロードし、SHA-256 固定値で検証され、Apache-2.0 の条件の下で扱われます。
- **データはローカルに：** デスクトップのワークスペースデータはアプリ保存域に保持され（再インストールを跨ぐ動作を検証済み）、Web のデータはそのブラウザーの保存域に置かれます。テレメトリなし、CleanText Studio アカウントなし。

関連ドキュメント：[プライバシー](docs/PRIVACY.md)、[AI のデータ処理](docs/AI_PRIVACY.md)、[API 設定](docs/API_CONFIGURATION.md)。

<!-- topic:architecture -->

## アーキテクチャ

以下の構成図とテスト結果は [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0) のものです。

両方の版で React と TypeScript の画面を共有しています。Tauri 2 は JSON Lines で Python エンジンと通信します。ブラウザーの Worker は Rust 製の表パーサーを WebAssembly で実行し、CLI と MCP サーバーは同じコードのネイティブライブラリを使います。 [Rust · WASM](docs/architecture/structure-core.md)

```mermaid
flowchart LR
    UI[React ワークスペース UI<br/>TypeScript + Vite] --> SHELL{実行シェル}
    SHELL -->|デスクトップ| TAURI[Tauri 2 Rust ホスト]
    TAURI -->|JSON Lines| SIDECAR[Python 3.12 サイドカー<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|Web| WORKERS[Web ワーカー<br/>ブラウザ内の整形と変換]
    SIDECAR --> MODELS[llama.cpp によるローカル推論<br/>GGUF + SHA-256 固定]
    SIDECAR --> CLOUD[BYOK プロバイダー<br/>OpenAI · DeepSeek · Anthropic · Gemini · 互換]
    CLI["cts / cts-mcp"] --> PY["Python"]
    PY --> NATIVE["cts-structure · Rust"]
    SIDECAR --> NATIVE
    WORKERS --> WASM["cts-structure · WebAssembly"]
```

```text
web/src/                 React UI、TypeScript ワーカー、ローカライズ
web/src-tauri/           Rust/Tauri 2 デスクトップホスト
web/src-tauri/python/    Python サイドカーとの JSON Lines ブリッジ
src/cleantext_studio/    Python エンジン：cleaners、document、math、intelligence、llm
engine/                  Rust · cts-structure · WASM
evaluation/              Prompt Studio の決定論的評価ケース
```

旧来の PySide6 デスクトップ（`python -m cleantext_studio.main`）は歴史的な v2.x アプリケーションで、コアの回帰テスト用に維持されています。v3.5.0 のデスクトップ製品のエントリーポイントではありません。

<!-- topic:quality -->

## 品質とエンジニアリング

[v3.5.0 · CI](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50100053589) · [Web](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50103973285) · [Windows](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-windows-installer-acceptance.json) · [macOS](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-macos-dmg-acceptance.json) · [Linux](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-linux-deb-acceptance.json)

- Python 3.12 · pytest · Vitest (77) · Playwright (Chromium, Firefox, WebKit, Mobile WebKit)
- Prompt Studio の決定論的評価：152/152 件（`evaluation/intelligence_cases.json`）。これはルール動作の測定であり、実モデルの出力品質の評価ではありません。
- 12 の翻訳カタログ 929 キー。UI 言語の一貫性、可視文字列監査、フリーズ整形動作の回帰、依存関係のセキュリティレビューは CI で実行。
- リリースには Windows、macOS、Linux のインストール検証記録、各環境のビルド情報、SHA-256 チェックサム、Web 版のソフトウェア部品表が含まれます。

<!-- topic:faq -->

## よくある質問

**モデルや API キーは必ず必要ですか？**

いいえ。整形、変換、プレビュー、書き出しはローカルで決定論的に動作します。AI 推論だけをローカルモデルまたはクラウドキーが要件になります。

**Web 版はドキュメントをアップロードしますか？**

コンテンツは送信しません。処理はブラウザのワーカー内で完結します。ただし GitHub Pages 上のページを開く行為自体は同ホストに接続するため、完全なオフライン運用はデスクトップ版またはダウンロードした Web アーカイブをご利用ください。

**Web とデスクトップの変換品質は同じですか？**

どちらの版でも対応する数式を編集可能な Word 数式として書き出せます。Web 版は OMML の一部に対応し、未対応の式はテキストで残して警告します。複雑な文書はデスクトップ版で確認してください。

**書き出した Word が見た目が期待のはなぜですか？**

Word には Markdown やコンバータが表現できないレイアウトやオブジェクトが含まれることがあります。診断情報と[フォーマットの注意点](docs/DOCUMENT_CONVERSION.md)を確認し、DOCX エディターで結果を点検してください。

**インストーラーに対する警告が出るのはなぜですか？**

Windows パッケージは未署名で、macOS パッケージは ad-hoc 署名・公証なしです。公式リリースからダウンロードしたことを確認し、チェックサムを検証してください。保護機能は無効にしないでください。

**言語・テーマの変更とアップデートはどうやりますか？**

**設定と情報**にテーマ（システム/ライト/ダーク）と 12 の言語があります。デスクトップのアップデート確認は stable または beta チャネルで動作し、該当プラットフォームのアセットとチェックサムへリンクします。

<!-- topic:contribute -->

## コントリビュート

コードを書かなくても貢献できます。ワークフローを試す、実際の利用事例を投稿する、再現可能な不具合を報告する、不自然な翻訳を指摘する——ドキュメントとローカライズも立派な貢献です。

1. 既存の [issue](https://github.com/SiriZhao/CleanText-Studio/issues) とプルリクエストを確認し、大きな変更は着手前に議論してください。
2. 不具合報告にはアプリのバージョン、OS、再現手順、期待結果と実際の結果を [バグ報告テンプレート](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml)に含めてください。
3. 翻訳改善は[翻訳ガイド](docs/TRANSLATION_GUIDE.md)と[用語集](docs/TRANSLATION_GLOSSARY.md)に従い、製品名・フォーマット名・コマンド・URL は変更しないでください。
4. 文書、翻訳、サンプルの修正については[貢献ガイド](CONTRIBUTING.md)をご覧ください。

公開 issue に機密文書、API キー、個人情報、未加工のログを添付しないでください。セキュリティ脆弱性は [SECURITY.md](SECURITY.md) の手順で非公開に報告してください。[GitHub のスター](https://github.com/SiriZhao/CleanText-Studio)はプロジェクト発見の一助になります。

<!-- topic:developer -->

## 開発者向け

> 以下のビルド手順には [v3.5.0 のソースコード](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0)を使用してください。このブランチでは配布資料、ガイド、サンプルを公開しています。開発は別のリポジトリで行います。既存の MIT ライセンスは引き続き有効です。 [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)

出荷済みデスクトップアプリは、React/TypeScript のワークスペース UI をホストする Tauri 2（Rust）と、JSON Lines で接続する Python 3.12 サイドカーで構成されます。CI では Node.js 24.14.0 と Rust stable が固定されています。

Web 開発（`web/` ディレクトリ）：

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # Vite 開発サーバー（Web モード）
npm run typecheck && npm test && npm run build
npx playwright install chromium firefox webkit
npm run e2e        # Playwright、Chromium/Firefox/WebKit
```

デスクトップ開発（まずリポジトリルート、次に `web/`）：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,mcp]" -c requirements.lock -c requirements-mcp.lock
cd web
rustup target add wasm32-unknown-unknown
npm ci
python src-tauri/build_sidecar.py   # お使いの OS 向けネイティブビルド
npm run tauri:dev                    # デスクトップアプリを実行
npm run tauri:build                  # インストーラーをパッケージ
```

Windows のデスクトップビルドは WebView2 と MSVC を使い、インストーラーには Inno Setup が必要です。コアの確認は `ruff check .`、`mypy src`、`python -m pytest`。CI ではさらにローカライズ、フリーズ整形、変換回帰、依存セキュリティ、プラットフォーム別パッケージングのゲートを実行します。旧来の PySide6 アプリ（`python -m cleantext_studio.main`）はコア回帰用に残っており、v3.5.0 の製品エントリーではありません。

<!-- topic:limitations -->

## 既知の制限

- 構造対応変換は可逆かつピクセル同一を保証しません。診断を確認し、重要な書き出しは対象アプリで開いて点検してください。
- デスクトップでの `.doc` 変換はローカルにインストールした LibreOffice が必要です。
- 編集可能な Word 数式へ変換できるのは対応する数式のみで、不正または非対応の式は手動確認が必要です。
- クラウド送信はご利用のプロバイダーの稼働状況、規約、課金に依存します。
- Windows パッケージは未署名、macOS パッケージは ad-hoc 署名で公証されていません。
- Prompt Studio の決定論的評価はルール動作を測定するもので、実モデルの出力品質は測定しません。

<!-- topic:license -->

## プロジェクト情報

CleanText Studio は [MIT ライセンス](LICENSE)で配布されます。変遷は[変更履歴](CHANGELOG.md)、脆弱性報告は[セキュリティポリシー](SECURITY.md)、依存の帰属表示は[第三者ライセンス](THIRD_PARTY_LICENSES.md)と[通知](THIRD_PARTY_NOTICES.md)、公開ビルドは [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases) を参照してください。モデルの重みは Apache-2.0 ライセンスで個別にダウンロードされます。メンテナー：SiriZhao。焦点を絞ったバグ報告、ドキュメント改善、ローカライズ貢献を歓迎します。
