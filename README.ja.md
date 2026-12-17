<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>テキスト、ドキュメント、AI ライティング、プロンプト設計のための、ローカルファーストなオープンソースのワークスペース。</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI 状態"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="最新リリース"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/SiriZhao/CleanText-Studio" alt="MIT ライセンス"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Web ワークスペースを開く</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">デスクトップ版をダウンロード</a> · <a href="docs/USER_GUIDE.md">ユーザーガイド</a></p>

<!-- release:begin -->
**CleanText Studio 3.5.0** · [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [最新リリース](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->

![v3.5.0 のテキスト整形ワークスペース：元テキストと構造化ドキュメントプレビュー](assets/screenshots/current/v3-cleanup-light.png)

CleanText Studio は、貼り付けたテキストや作業用ドキュメントを、クリーンで構造化された Markdown・TXT・Word ファイルに整え、通常のクリーナーが止まる場所から先まで進みます。5 つのワークスペースが 1 つのアプリでつながり、すべてデバイス上で動作します。ルールを細かく制御できる**テキスト整形**、Word の表や数式を保真する**ファイル変換**、校正・推敲・書き換えを Diff レビューで安全に行う**AI ライティング（AI Writing）**、構造化プロンプトを作成・検証・バージョン管理する**プロンプトスタジオ（Prompt Studio）**、モデル・プロバイダー・言語・テーマ・保存先・更新をまとめる**設定**。

クラウドへの送信は、自分のプロバイダーを設定し、送信をその都度確認した場合にのみ発生します。主要なワークフローにアカウント、API キー、モデルのダウンロードは不要です。

[**ブラウザで試す**](https://sirizhao.github.io/CleanText-Studio/) · [**デスクトップ版をダウンロード**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [ユーザーガイドを読む](docs/USER_GUIDE.md)

CleanText Studio が仕事に役立ったら、[スターを付けて](https://github.com/SiriZhao/CleanText-Studio)もっと多くの人に届けてください。

<!-- topic:toc -->

## このページの構成

[新機能](#v350-の新機能) · [ワークスペース](#ワークスペース) · [製品ツアー](#製品ツアー) · [デスクトップと Web](#デスクトップと-web) · [ダウンロードとインストール](#ダウンロードとインストール) · [クイックスタート](#クイックスタート) · [プライバシー](#プライバシーとローカルファースト) · [アーキテクチャ](#アーキテクチャ) · [品質](#品質とエンジニアリング) · [FAQ](#よくある質問) · [コントリビュート](#コントリビュート) · [開発者向け](#開発者向け)

<!-- topic:whats-new -->

## v3.5.0 の新機能

AI Writing では変更を一つずつ確認して原文に反映できます。Prompt Studio ではタスクを入力してテンプレートを選び、必要なときにライブラリや設定を開けます。

区切り行が欠けた表を復元し、対応する数式を編集可能な Word 数式として出力します。ソース版には共通の Rust/WASM 解析処理、CLI、ローカル MCP サーバーを追加しました。

[CLI / MCP](docs/AUTOMATION.md) · [Showcase](docs/showcase.md) · [Rust / WASM](docs/architecture/structure-core.md) · [v3.5.0 (EN)](docs/release/v3.5.0.en.md)

- **AI ライティング（AI Writing）** — 校正、推敲、短縮、拡張、スタイル変換、翻訳、カスタム指示。ツールごとの詳細設定、コンテンツ保護、選択範囲だけの処理、変更を本文に反映する前の Diff レビューに対応。
- **プロンプトスタジオ（Prompt Studio）** — 構造化プロンプトの作業台：9 カテゴリ 90 の内蔵テンプレート、セクションと変数、行範囲指定付きの添付、トークン予算、静的レビュー、アサーション、第 2 モデルとの比較、リビジョン管理、アセットのインポート/エクスポート。
- **ローカルモデル管理** — ハードウェアを考慮した推奨、Qwen3.5-2B と Qwen3.5-4B の GGUF を SHA-256 固定検証付きでダウンロード、進捗表示とキャンセル、保存ディレクトリの選択、同梱の llama.cpp ランタイムでの推論。
- **クラウドプロバイダー（BYOK）** — OpenAI、DeepSeek、Anthropic、Gemini、OpenAI 互換エンドポイントに対応。キーは OS の資格情報ストアまたはセッション内にのみ保持され、設定ファイルには書き込みません。
- **ネットワーク一括スイッチ** — ネットワーク設定をオフにすると、モデルのダウンロードもすべてのクラウドリクエストも止まります。
- **アップデートチャネル** — stable と beta の 2 チャネルで GitHub Releases を確認し、プラットフォームに一致するアセットとチェックサムを検証。
- **軽くなったワークスペース** — 共通の細い幅調整バー、ワークスペースを切り替えても保持される下書き、再インストールを生き延びる Prompt Studio のデータ（Windows の受け入れ検証記録で確認済み）。
- **3 プラットフォーム正式リリース** — Windows x64 インストーラー、macOS arm64 DMG、Linux x86_64 DEB、そしてオフライン Web ZIP。各パッケージにビルドマニフェストを同梱し、CI でインストール・起動・アップグレード・アンインストールの実機検証を実施。

<!-- topic:why -->

## このような設計にした理由

ブラウザやチャット、AI ツールからコピーしたテキストは、崩れた改行、余計な Markdown 記号、不揃いな列表を連れてきます。Word において見出し、表のセル、数式は単なる文字列の並びではなく、単純な検索置換では「役に立つ構造」と「整形のノイズ」を確実に見分けられません。CleanText Studio はドキュメントをモデルとして扱います。見出し、列表、表、リンク、コード、対応する数式はプレビューで構造的に表示され、フォーマットが許す限り変換を通過し、書き出し時には Word ネイティブの表と編集可能な OMML 数式になります。

この構造優先の視点は AI の場面にも続きます。ライティングのリクエストは送信内容を事前に表示し、結果はレビュー可能な Diff として返ります。プロンプトはセクション、変数、選択したコンテキストから組み立てられ、トークン予算が常に見えます。プロバイダーを設定して送信を確定しない限り、テキストがデバイスから外部に出ることはありません。

<!-- topic:features -->

## ワークスペース

### テキスト整形

Markdown 記号、絵文字、分断されたアクションラベル、単独の URL、段落区切り、数式の扱いを細かく選択できます。元テキストと結果をテキスト表示または構造化プレビューで比較し、コピーあるいは TXT・Markdown・DOCX へ書き出します。`Ctrl + Enter` で実行。整形は決定論的で、AI サービスを必要としません。

### ファイル変換

Markdown、TXT、DOCX はどちらのクライアントでも双方向に変換できます。デスクトップではファイルキュー、ローカル LibreOffice 連携による旧来のバイナリ `.doc`、結合セルを含む Word ネイティブの表、認識した LaTeX 系・OMML 数式の編集可能な Word 数式としての書き出しが利用できます。要確認の内容は診断情報が示します。変換はピクセル単位で同じレイアウトを保証するものではありません。詳細は[変換ガイド](docs/DOCUMENT_CONVERSION.md)を参照してください。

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
- **9 カテゴリ 90 の内蔵テンプレート：** コーディング（実装、バグ修正、アーキテクチャレビュー、リファクタ、テスト、コードレビュー）、研究（文献レビュー、論文テーマ、査読返信、方法審査）、マルチエージェント委任、Codex や Claude Code 風の開発タスク、画像生成、トークン最適化、汎用アシスタント、自作テンプレート。テンプレートは外部コーディングエージェント向けの指示文を作るものであり、本アプリがエージェントを呼び出し・制御したり、Codex や Claude Code と公式統合したりするものではありません。
- **添付とコンテキスト：** テキストやファイルを行範囲や要約付きで添付し、プロジェクトコンテキストと合わせてモデルに入れる内容を精密に制御。
- **トークン予算：** 既定 8192。アセンブル中に推定値をセクション別に内訳表示し、超過時は段階的に警告。
- **品質ゲート：** 静的レビューが指摘を出しワンクリック修正も可能。アサーション（`contains:`、`json`、`maxLength:`）、テスト入力、温度、第 2 モデル比較で組み立て結果を検証。
- **バージョンと再利用：** リビジョン履歴はフィールド Diff と復元に対応。プロフィール、ポリシー、ワークフローノードでチームの約束事を資産化。
- **決定論的アセンブルは両クライアントで：** 組み立て、書き出し、アサーションは Web でもデスクトップでも動作。第 2 モデル比較とライブ推論はデスクトップ環境が必要です。

### 設定とモデル管理

- **外観：** システム追従/ライト/ダークのテーマ、12 の表示言語（アラビア語は RTL レイアウト）。
- **AI とモデル（デスクトップ）：** ローカルモデルカタログ、ダウンロードとキャンセル、保存ディレクトリ、既定モデルの選択。推論は同梱の llama.cpp ランタイムで実行。
- **プロバイダー（デスクトップ）：** OpenAI、DeepSeek、Anthropic、Gemini、OpenAI 互換エンドポイントを BYOK で設定し、キーは OS の資格情報ストアへ。
- **プライバシー：** ネットワークマスタースイッチとデータ境界の説明。
- **保存：** ワークスペースのバックアップ出力/読み込み、キャッシュ削除。
- **情報とアップデート：** バージョン、リリースノート、アップデートチャネル（stable/beta）、手動確認。

<!-- topic:showcase -->

## 製品ツアー

リリース済みの v3.5.0 ワークスペースの実画面です（Web ビルド。デスクトップ版も同一のインターフェースを使用します）。

| AI ライティング | プロンプトスタジオ |
| --- | --- |
| ![校正・推敲・短縮・拡張・書き換えツールを並べた AI Writing ワークスペース](assets/screenshots/current/v3-ai-writing.png) | ![Prompt Studio のタスクとセクション、保存したバージョン](assets/screenshots/current/v3-prompt-studio.png) |

| モデル管理 | テキスト整形（ダークテーマ） |
| --- | --- |
| ![ローカルモデルのダウンロードとプロバイダー設定画面](assets/screenshots/current/v3-model-settings.png) | ![ダークテーマのテキスト整形ワークスペース](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>その他の画面：ファイル変換、設定、モバイル、右から左へ</summary>

![元ファイルとドキュメントプレビューを表示するファイル変換ワークスペース](assets/screenshots/current/v3-conversion.png)

![外観と言語の選択肢を表示する設定ワークスペース](assets/screenshots/current/v3-settings.png)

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
| 複数ファイル | ファイルキュー | 1 ファイルずつ |
| ファイルごとのサイズ上限 | システムのリソースに依存 | 20 MiB |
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
| アップデート確認とチャネル | 対応 | メンテナーがデプロイ |
| 言語とテーマ | 12 言語。ライト、ダーク、システム | 12 言語。ライト、ダーク、システム |

Web クライアントは静的アプリで、ワーカーが選択したファイルをブラウザ内で処理し、整形・変換のワークフローはコンテンツをアップロードしません。ただしホスト済みページの読み込み自体はそのホストに接続するため、完全なオフライン動作は保証されません。単一の軽い作業なら Web、キュー処理、旧 `.doc`、より高い Word 保真度、モデルと推論はデスクトップを選んでください。

<!-- topic:download -->

## ダウンロードとインストール

[v3.5.0 リリース](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0)は標準インストーラーのみを配布します。

| プラットフォーム | アセット | インストール方法 |
| --- | --- | --- |
| Windows x64 | `CleanText-Studio-v3.5.0-Windows-x64-Setup.exe` | Setup を実行し、ユーザー単位または全ユーザーを選択。アンインストールは Windows の設定から |
| macOS Apple Silicon（arm64） | `CleanText-Studio-v3.5.0-macOS-arm64.dmg` | DMG を開いてアプリをアプリケーションフォルダへドラッグ。削除すればアンインストール完了 |
| Linux x86_64（Ubuntu 24.04） | `CleanText-Studio-v3.5.0-Linux-x86_64.deb` | `sudo apt install ./CleanText-Studio-v3.5.0-Linux-x86_64.deb`。削除はパッケージマネージャーで |
| オフライン Web アーカイブ | `CleanText-Studio-v3.5.0-Web.zip` | 展開して静的ファイルをローカルで配信 |

v3.0.0 からデスクトップ配布にポータブル ZIP、macOS ZIP、Linux tar.gz は含みません。過去ビルドは[リリース履歴](https://github.com/SiriZhao/CleanText-Studio/releases)に残っています。各パッケージには正確なソースコミットとタグを記録した `BUILD_MANIFEST.json` が同梱されます。

Windows パッケージは未署名です。macOS パッケージは ad-hoc 署名で公証（notarization）を受けていないため、システムが警告を表示する場合があります。ダウンロード元が公式リリースであることを確認し、チェックサムを検証してください。システムの保護機能は無効にしないでください。初回起動時は、モデルのダウンロードやクラウドプロバイダーの利用を予定する場合に限りネットワークアクセスを許可してください。

同一リリースの `SHA256SUMS.txt` で完全性を確認できます。Windows PowerShell の例：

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

### AI ライティングで校正する

**AI ライティング**でテキストを選択し、*選択テキストを処理*を有効にして**校正**を選び、**生成**を実行します。モデルを設定したデスクトップでは、送信内容プレビューを確認してから確定し、結果は Diff ビューでレビューして承認分だけ適用できます。

### Prompt Studio でプロンプトを作る

テンプレート（例えばコーディングカテゴリの*バグを修正*）を選び、目的と変数を入力し、対象コード範囲を添付し、トークン見積もりを予算と照合し、静的レビューを回してから、組み立てたプロンプトを書き出します。プロンプトの進化に合わせてバージョンを保存してください。

### エージェント用の作業コンテキストを整える

ファイル変換の**AI エージェント向け Markdown**（Agent-ready）プリセットを使うと、番号付き手順を再構成しつつコードフェンス、パス、指示文を保持したまま出力できます。このプリセットは決定論的で、エージェントを呼び出したり制御したりはしません。

### モデルを設定する（デスクトップ）

**設定と情報 → AI とモデル**でローカルの Qwen3.5 モデルをダウンロードするか（利用環境を考慮した推奨付き）、**プロバイダー**で自分の OpenAI・DeepSeek・Anthropic・Gemini・OpenAI 互換キーを追加してください。ネットワークスイッチは両方を一括して制御します。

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
| ローカルモデル運用 | テキストを外に出さずに校正 | デスクトップで Qwen3.5 をダウンロードし、ネットワークをオフに維持 |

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

単なる作業リストはリストのまま残ります。`$x^2 + y^2 = z^2$` のような対応数式は、デスクトップの DOCX 経路で編集可能な Word 数式として出力される場合があります。Web 出力では数式はテキストになります。

Prompt Studio では、*バグを修正*テンプレートが目的・手順・要件・受け入れ基準を変数から組み立て、選択したコード範囲を添付し、予算に対するトークン見積もりを報告し、`contains:再現手順` のようなアサーションを納品前に実行します。

<!-- topic:privacy -->

## プライバシーとローカルファースト

- **既定はデバイス内で完結：** 整形、構造化プレビュー、変換、決定論的なプロンプト組み立て、静的レビュー、書き出しにアカウント、キー、ネットワークは不要です。
- **ブラウザはファイルをブラウザに置いたまま処理します：** Web ワーカーは選択したファイルをローカルで扱い、ワークフローはコンテンツをアップロードしません。ただしホスト済みページの読み込みは引き続きそのホストへ接続します。
- **ネットワークはオプトインで明示的：** デスクトップのネットワークスイッチがモデルダウンロードとすべてのクラウドリクエストを締めます。プロバイダーへのリクエストは選択テキスト・プロバイダー・モデル・サイズを表示し、確定後に送信されます。
- **キーは OS に保持：** API キーは対応環境では OS の資格情報ストアへ、それ以外ではセッション内のみ。設定 JSON に書き込むことはありません。
- **クラウドプロバイダー側の保持**はその利用規約とプライバシーポリシーに従います。機微コンテンツの検査はベストエフォートなので、送信前に自身の目で確認してください。
- **ローカルモデル**の推論はあなたのマシン上で実行。重みは個別にダウンロードし、SHA-256 固定値で検証され、Apache-2.0 の条件の下で扱われます。
- **データはローカルに：** デスクトップのワークスペースデータはアプリ保存域に保持され（再インストールを跨ぐ動作を検証済み）、Web のデータはそのブラウザーの保存域に置かれます。テレメトリなし、CleanText Studio アカウントなし。

関連ドキュメント：[プライバシー](docs/PRIVACY.md)、[AI のデータ処理](docs/AI_PRIVACY.md)、[API 設定](docs/API_CONFIGURATION.md)。

<!-- topic:architecture -->

## アーキテクチャ

1 つの React ワークスペース UI が両方のシェルで動きます。デスクトップは Tauri 2 に UI を埋め込み、Rust ホストと JSON Lines サイドカー経由で Python エンジンへ到達します。Web クライアントは整形と対応変換を TypeScript ワーカーで実行します。

```mermaid
flowchart LR
    UI[React ワークスペース UI<br/>TypeScript + Vite] --> SHELL{実行シェル}
    SHELL -->|デスクトップ| TAURI[Tauri 2 Rust ホスト]
    TAURI -->|JSON Lines| SIDECAR[Python 3.12 サイドカー<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|Web| WORKERS[Web ワーカー<br/>ブラウザ内の整形と変換]
    SIDECAR --> MODELS[llama.cpp によるローカル推論<br/>GGUF + SHA-256 固定]
    SIDECAR --> CLOUD[BYOK プロバイダー<br/>OpenAI · DeepSeek · Anthropic · Gemini · 互換]
```

```text
web/src/                 React UI、TypeScript ワーカー、ローカライズ
web/src-tauri/           Rust/Tauri 2 デスクトップホスト
web/src-tauri/python/    Python サイドカーとの JSON Lines ブリッジ
src/cleantext_studio/    Python エンジン：cleaners、document、math、intelligence、llm
evaluation/              Prompt Studio の決定論的評価ケース
```

旧来の PySide6 デスクトップ（`python -m cleantext_studio.main`）は歴史的な v2.x アプリケーションで、コアの回帰テスト用に維持されています。v3.5.0 のデスクトップ製品のエントリーポイントではありません。

<!-- topic:quality -->

## 品質とエンジニアリング

[v3.5.0 · GitHub Actions](https://github.com/SiriZhao/CleanText-Studio/actions/workflows/release.yml)

- Python 3.12 · pytest · Vitest (77) · Playwright (Chromium, Firefox, WebKit, Mobile WebKit)
- Prompt Studio の決定論的評価：152/152 件（`evaluation/intelligence_cases.json`）。これはルール動作の測定であり、実モデルの出力品質の評価ではありません。
- 12 の翻訳カタログ 929 キー。UI 言語の一貫性、可視文字列監査、フリーズ整形動作の回帰、依存関係のセキュリティレビューは CI で実行。
- リリースゲート：3 プラットフォームの実機インストール受け入れ（インストール・起動・アップグレード・アンインストール）、リリースマニフェスト、SHA256SUMS、SBOM、ビルド追溯性。

<!-- topic:faq -->

## よくある質問

**モデルや API キーは必ず必要ですか？**

いいえ。整形、変換、プレビュー、書き出しはローカルで決定論的に動作します。AI 推論だけをローカルモデルまたはクラウドキーが要件になります。

**Web 版はドキュメントをアップロードしますか？**

コンテンツは送信しません。処理はブラウザのワーカー内で完結します。ただし GitHub Pages 上のページを開く行為自体は同ホストに接続するため、完全なオフライン運用はデスクトップ版またはダウンロードした Web アーカイブをご利用ください。

**Web とデスクトップの変換品質は同じですか？**

どちらも構造解析しますが保真度は異なります。デスクトップは対応構造を保持し、認識した数式を編集可能な Word 数式として出力できます。Web は Word 固有オブジェクトを簡略化する場合があり、数式はテキストで出力されます。バイナリ `.doc` はデスクトップとローカル LibreOffice が必要です。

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
4. 開発者はフォーク → ブランチ → テスト追加 → プルリクエストの順に。[CONTRIBUTING.md](CONTRIBUTING.md)と[開発ガイド](docs/DEVELOPMENT.md)を先にお読みください。

公開 issue に機密文書、API キー、個人情報、未加工のログを添付しないでください。セキュリティ脆弱性は [SECURITY.md](SECURITY.md) の手順で非公開に報告してください。[GitHub のスター](https://github.com/SiriZhao/CleanText-Studio)はプロジェクト発見の一助になります。

<!-- topic:developer -->

## 開発者向け

出荷済みデスクトップアプリは、React/TypeScript のワークスペース UI をホストする Tauri 2（Rust）と、JSON Lines で接続する Python 3.12 サイドカーで構成されます。CI では Node.js 24.14.0 と Rust stable が固定されています。

Web 開発（`web/` ディレクトリ）：

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # Vite 開発サーバー（Web モード）
npm run typecheck && npm test && npm run build
npm run e2e        # Playwright、Chromium/Firefox/WebKit
```

デスクトップ開発（まずリポジトリルート、次に `web/`）：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
cd web
python src-tauri/build_sidecar.py   # お使いの OS 向けネイティブビルド
npm run tauri:dev                    # デスクトップアプリを実行
npm run tauri:build                  # インストーラーをパッケージ
```

Windows のデスクトップビルドは WebView2 と MSVC を使い、インストーラーには Inno Setup が必要です。コアの確認は `ruff check .`、`mypy src`、`python -m pytest`。CI ではさらにローカライズ、フリーズ整形、変換回帰、依存セキュリティ、プラットフォーム別パッケージングのゲートを実行します。旧来の PySide6 アプリ（`python -m cleantext_studio.main`）はコア回帰用に残っており、v3.5.0 の製品エントリーではありません。

<!-- topic:limitations -->

## 既知の制限

- 構造対応変換は可逆かつピクセル同一を保証しません。診断を確認し、重要な書き出しは対象アプリで開いて点検してください。
- Web は 1 ファイルずつ、20 MiB 上限で、`.doc`・モデル管理・推論には対応しません。
- ブラウザでの DOCX 読み込みは Word オブジェクトを簡略化する場合があります。数式出力は編集可能な OMML ではなくテキストです。
- デスクトップでの `.doc` 変換はローカルにインストールした LibreOffice が必要です。
- 編集可能な Word 数式へ変換できるのは対応する数式のみで、不正または非対応の式は手動確認が必要です。
- ローカル推論は同梱の llama.cpp ランタイムが管理する Qwen3.5-2B/4B GGUF モデルが対象で、他のモデルファイルは管理しません。
- クラウド送信はご利用のプロバイダーの稼働状況、規約、課金に依存します。
- Windows パッケージは未署名、macOS パッケージは ad-hoc 署名で公証されていません。
- Prompt Studio の決定論的評価はルール動作を測定するもので、実モデルの出力品質は測定しません。

<!-- topic:license -->

## プロジェクト情報

CleanText Studio は [MIT ライセンス](LICENSE)で配布されます。変遷は[変更履歴](CHANGELOG.md)、脆弱性報告は[セキュリティポリシー](SECURITY.md)、依存の帰属表示は[第三者ライセンス](THIRD_PARTY_LICENSES.md)と[通知](THIRD_PARTY_NOTICES.md)、公開ビルドは [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases) を参照してください。モデルの重みは Apache-2.0 ライセンスで個別にダウンロードされます。メンテナー：SiriZhao。焦点を絞ったバグ報告、ドキュメント改善、ローカライズ貢献を歓迎します。
