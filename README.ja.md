<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio のロゴ"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>文書を整えて、次の作業へ。</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">MIT License</a> · Tauri 2 · React · Rust · Python sidecar · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Web 版を試す</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">デスクトップ版を入手</a> · <a href="docs/USER_GUIDE.md">ユーザーガイド</a></p>

<!-- release:begin -->
**CleanText Studio 3.0.0** · [v3.0.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) · [最新リリース](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![CleanText Studio のテキストクリーニング画面](assets/screenshots/current/v3-cleanup-light.png)

CleanText Studio は、コピーした文章や日々の文書を、読みやすく構造の整った Markdown、TXT、Word ファイルに整理するオープンソースのワークスペースです。テキストのクリーニング、形式変換、プレビュー、構造の確認を一か所で行えます。デスクトップ版は複数ファイルの処理や Word 文書の扱いに適しており、Web 版はインストール不要で一つのファイルを手軽に処理できます。

[**Web 版を試す**](https://sirizhao.github.io/CleanText-Studio/) · [**デスクトップ版をダウンロード**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [ユーザーガイドを読む](docs/USER_GUIDE.md)

学習や仕事、開発に役立ったら、[GitHub で Star](https://github.com/SiriZhao/CleanText-Studio) を付けて、このプロジェクトを必要とする人に知らせてください。

<!-- topic:toc -->
## 目次

[使う理由](#cleantext-studio-を使う理由) · [主な機能](#主な機能) · [デスクトップ版とweb版](#デスクトップ版と-web-版) · [まず試す](#5分で始める) · [利用シーン](#利用シーン) · [形式対応](#形式対応表) · [例](#再現できる処理例) · [構成](#アーキテクチャの概要) · [プライバシー](#プライバシーとデータ管理) · [FAQ](#よくある質問) · [参加する](#プロジェクトへの参加)

<!-- topic:why -->
## CleanText Studio を使う理由

Web ページやチャット、AI ツールからコピーした文章には、不自然な改行、余分な Markdown 記号、ばらばらな箇条書きが混ざることがあります。Word 文書の見出し、表のセル、数式は単なる文字列ではありません。検索・置換だけでは、役立つ構造と不要な書式を安全に見分けにくいものです。

CleanText Studio では、文書を整えて形式を変換し、構造化プレビューや診断を確認してから書き出せます。Markdown は見出し、リスト、リンク、コード、表を軽量な記号で表すテキスト形式、DOCX は Word の編集可能な文書形式です。相互変換することで、編集や共有を続けたり、AI の作業に使う情報をまとめたりできます。

Web 版はインストールせずに試せます。どちらの版も CleanText Studio のアカウント登録は不要です。MIT License のオープンソースで、基本的なクリーニングと変換に AI サービス、API キー、モデル利用料は必要ありません。

<!-- topic:features -->
## 主な機能

- **テキストクリーニング：** Markdown 記号、段落・改行、URL、分割された操作ラベルの扱いを選べます。結果を確認してからコピーや書き出しができます。
- **文書構造を維持：** 見出し、段落、リスト、リンク、コード、表、対応する数式を文書の要素として扱い、記号を一律に削除しません。
- **Markdown・TXT・Word の変換：** Markdown、UTF-8 テキスト、DOCX の読み込みと書き出しに対応します。確認が必要な要素は診断に表示されます。
- **表と数式：** デスクトップ版は Word の表、対応する結合セル、認識可能な LaTeX 風または OMML 数式を扱います。対応数式は編集可能な Word 数式として出力できますが、LaTeX 全般を完全に扱うものではありません。
- **Agent-ready Markdown：** 規則ベースのプリセットで、認識できる手順や箇条書きを整え、コードフェンス、パス、指示文を保持します。Codex、Claude Code などの Agent を呼び出したり、制御・公式連携したりはしません。
- **任意の AI 改善：** デスクトップ版でプロバイダーと自分の API キーを設定し、選択テキストとリクエスト内容を確認してから送信できます。提案は確認後に採用します。
- **多言語 UI：** 両方のクライアントでアラビア語 RTL を含む 12 言語と、ライト、ダーク、システム連動のテーマを利用できます。



- **AI Writing と Prompt Studio：** v3.0.0 候補版では、校正・推敲・書き換え・変更レビューに対応するデスクトップ作業スペースと、デスクトップ／Web で使えるプロンプト編集を追加します。モデル設定と推論にはデスクトップ版が必要です。クラウドサービスには利用者自身の認証情報を設定してください。

<!-- topic:desktop -->
<!-- topic:web -->
## デスクトップ版と Web 版

| 機能 | デスクトップ | Web |
| --- | --- | --- |
| Markdown、TXT、DOCX の入出力 | 対応 | 対応 |
| 旧形式のバイナリ `.doc` | ローカルの LibreOffice が必要 | 非対応 |
| 複数ファイル | キューに追加 | 1 ファイルずつ |
| ファイルサイズ上限 | 利用可能なシステム資源による | 1 ファイルあたり 20 MiB |
| Word の表・結合セル | ネイティブ表と対応する結合構造 | 読み込み時に構造を簡略化する場合あり |
| Word 数式 | 対応する OMML は編集可能なまま保持可能 | 数式はテキストとして表現 |
| 任意の AI 改善 | 自分のプロバイダー設定で利用可能 | なし |
| 言語とテーマ | 12 言語、ライト・ダーク・システム | 12 言語、ライト・ダーク・システム |

Web 版は静的なブラウザーアプリです。Web Worker が選択したファイルをブラウザー内で処理するため、クリーニングや変換の際にファイル内容をアップロードしません。ホストされたサイトを開く通信は発生し、オフライン動作は保証されません。手軽な単一ファイル処理には Web 版、ファイルキュー、旧形式 `.doc`、より多くの Word 構造、任意の AI 改善にはデスクトップ版が向いています。

![CleanText Studio の文書変換ワークスペース](assets/screenshots/current/desktop-conversion.png)

<!-- topic:getting-started -->
## 5分で始める

### Web 版を試す

1. [CleanText Studio Web ワークスペース](https://sirizhao.github.io/CleanText-Studio/)を開きます。アカウントも API キーも不要です。
2. サイドバーで **Text Cleaning** または **Document Conversion** を選びます。
3. 入力欄に文章を貼り付けるか、**Open file** から 20 MiB 以下の Markdown、TXT、DOCX を選びます。
4. 変換する場合は出力形式と、必要に応じて **Agent-ready Markdown** などのプリセットを選びます。
5. **Clean text** または **Convert** を実行し、プレビューと診断を確認してから **Copy** または **Download** を選びます。

太字の名称は英語 UI の実際の表示です。UI は 12 言語に切り替えられます。Web 版はバイナリ `.doc`、一括処理、AI 改善には対応しません。DOCX 固有の要素は簡略化される場合があり、数式は Word のネイティブ数式ではなくテキストになります。詳しくは[変換ガイド](docs/DOCUMENT_CONVERSION.md)をご覧ください。

### チュートリアル 1：AI ツールからコピーした文章を整える

**Text Cleaning** を開き、文章を貼り付け、元の内容に合ったクリーニング項目を選んで実行します。テキスト表示または文書プレビューで見出し、リスト、リンク、数式を確認します。問題がなければ Markdown、TXT、DOCX にコピーまたは書き出します。確認が終わるまでは元の文書も残してください。

### チュートリアル 2：Markdown を編集可能な Word 文書にする

**Document Conversion** を開き、`.md` ファイルを選び、出力を DOCX に設定して、文書に合う構造プリセットを選択します。変換後にプレビュー、診断、表、数式を確認し、DOCX をダウンロードして Word などのエディターで開きます。ページレイアウトが完全に一致するとは限らないため、出力も確認してください。

### チュートリアル 3：Agent 用の Markdown を準備する

デスクトップ版の **Document Conversion** で TXT または DOCX を開き、Markdown 出力と **Agent-ready Markdown** を選びます。書き出し前に見出し、手順、箇条書き、コード、パス、診断を確認し、生成した Markdown を利用する Agent の指示やコンテキストに加えます。文書を整えるのは CleanText Studio であり、Agent は別途ユーザーが実行します。

<!-- topic:download -->
## ダウンロードとインストール

デスクトップ版は[最新の GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest)から入手できます。

- **Windows x64：** 標準インストール用の Inno Setup インストーラー `CleanText-Studio-v3.0.0-Windows-x64-Setup.exe`。
- **macOS Apple Silicon（arm64）：** `CleanText-Studio-v3.0.0-macOS-arm64.dmg`。
- **Linux x86_64（Ubuntu 24.04）：** `CleanText-Studio-v3.0.0-Linux-x86_64.deb`。
- **Web：** ブラウザーワークスペースのオフラインコピー `CleanText-Studio-v3.0.0-Web.zip`。完全なオフライン動作は保証されません。

v3.0.0 以降、デスクトップ版は標準インストーラーのみを提供し、Portable ZIP、macOS ZIP、Linux tar.gz は同梱しません。これらの旧形式はリリース履歴に残ります。各パッケージには正確なソースコミットとタグを示す `BUILD_MANIFEST.json` が含まれます。

Windows 版は署名されていません。macOS 版も署名・公証されていないため、OS が警告を出す場合があります。公式 Release から取得したこととチェックサムを確認し、OS の保護機能を無効にしないでください。Windows インストーラーはシステム設定からアンインストールできます。Portable 版は展開したフォルダーを削除します。macOS は展開後、通常のセキュリティ手順に従ってください。Linux でシステムライブラリー不足の表示が出た場合は Release の説明を確認してください。

同じ Release の `SHA256SUMS.txt` をダウンロードし、パッケージのハッシュと照合します。Windows PowerShell の例：

```powershell
Get-FileHash .\CleanText-Studio-v3.0.0-Windows-x64-Setup.exe -Algorithm SHA256
```

ハッシュ照合は公開された値との一致確認であり、コード署名ではありません。詳しくは[ビルドとリリース](docs/RELEASE.md)をご覧ください。

<!-- topic:privacy -->
## プライバシーとデータ管理

基本的なクリーニング、プレビュー、文書変換はローカルで実行されます。Web Worker は選択したファイルをブラウザー内で処理し、クリーニングや変換で内容をアップロードしません。ホストされた Web ページを開く通信は発生し、オフライン利用は保証されません。

AI 改善はデスクトップ版の任意機能です。プロバイダーを設定し、テキストを選び、リクエストを確認して送信を承認すると、選択した文章が設定先に送られます。送信先での保存や利用は各プロバイダーのポリシーに従います。対応環境では API キーを OS の資格情報ストアに保存できます。セッション中だけ保持する設定もあり、通常の設定 JSON には保存されません。機密情報の検出は最善努力であり、保証ではありません。送信前に文章とプロバイダーを確認してください。

[プライバシー](docs/PRIVACY.md)、[AI のデータ処理](docs/AI_PRIVACY.md)、[API 設定](docs/API_CONFIGURATION.md)、[セキュリティポリシー](SECURITY.md)もご確認ください。

<!-- topic:scenarios -->
## 利用シーン

| 利用者 | たとえばこんな作業 | おすすめの使い方 |
| --- | --- | --- |
| 初めて使う方 | Web やチャットからコピーした改行を整える | 貼り付けてプレビューを確認し、結果をコピーまたは保存 |
| 学生 | 講義ノートや復習資料をまとめる | 見出しとリストを保ち、編集できる DOCX に書き出す |
| 研究者 | 対応する数式や表を Word に移す | デスクトップで変換し、数式と表の診断を確認 |
| オフィスワーカー | 会議メモやレポートを整理する | TXT、Markdown、DOCX を開き、構造を確認して出力 |
| ライター | 原稿を別の形式で使う | プレビューを比較してから共有 |
| AI ツール利用者 | タスク指示やプロジェクト情報をまとめる | Agent-ready Markdown に出力し、コードとパスを確認 |
| 開発者 | 仕様書やリポジトリのメモを整える | 見出し、リンク、リスト、コードを読みやすくする |

<!-- topic:conversion -->
## 形式対応表

表にある入力形式は、各クライアントで記載の出力形式に変換できます。バイナリ `.doc` は古い Word 形式であり、DOCX の別名ではありません。

| 入力 | デスクトップの出力 | Web の出力 | 備考 |
| --- | --- | --- | --- |
| Markdown | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 構造を解析してプレビュー・出力 |
| TXT | Markdown、TXT、DOCX | Markdown、TXT、DOCX | 構造認識は内容とプリセットによる |
| DOCX | Markdown、TXT、DOCX | Markdown、TXT、DOCX | Web では Word 固有要素を簡略化する場合あり |
| バイナリ `.doc` | Markdown、TXT、DOCX（ローカル LibreOffice が必要） | 非対応 | LibreOffice を別途インストール |

デスクトップ版は構造化された文書ツリーで対応要素を扱い、ネイティブ表、対応する結合セル、認識可能な数式を保持できます。ヘッダー、フッター、テキストボックス、コメント、フィールド、脚注、画像、複雑な表、非対応数式は完全に往復できない場合があります。Markdown で表現できない Word レイアウトもあります。診断を確認し、重要なファイルは出力先のアプリで開いてください。どの変換も完全な無損失や見た目の一致を保証しません。詳しくは[文書変換ガイド](docs/DOCUMENT_CONVERSION.md)をご覧ください。

<!-- topic:examples -->
## 再現できる処理例

Agent-ready Markdown プリセットは、認識できる番号付き手順を規則に従って整理します。内容をモデルに書き換えさせる機能ではありません。

**入力テキスト**

```text
1. プロジェクトの目的
対象読者と範囲を説明する。
2. 制約
元ファイルを変更しない。
```

**デスクトップ変換の実際の出力**

```markdown
# プロジェクトの目的
対象読者と範囲を説明する。
## 制約
元ファイルを変更しない。
```

通常の作業リストは内容をそのまま保ちます。

```text
- 元資料を確認
- 警告を確認
- 結果を書き出す
```
Markdown でもリストのまま保持され、見出しへの変換やモデルによる書き換えは行いません。

`$x^2 + y^2 = z^2$` のような対応数式は、デスクトップ版 DOCX で編集可能な Word 数式として書き出せる場合があります。診断と実際の出力を確認してください。LaTeX 全般への対応を示す例ではなく、Web 版では数式はテキストになります。

<!-- topic:architecture -->

## アーキテクチャの概要

デスクトップ版の UI は Tauri 2、React、TypeScript で構成し、Rust ホストからバージョン付き JSON Lines の Python sidecar に接続して文書処理とモデル機能を提供します。Web 版は静的な React/Vite アプリで、TypeScript worker がブラウザー内でテキスト整形と対応する形式変換を実行します。プロンプト編集は Web でも利用でき、モデル設定と推論はデスクトップ版に限られます。

```text
web/src/                 React UI, TypeScript workers, localization
web/src-tauri/           Rust/Tauri desktop host
web/src-tauri/python/    JSON Lines bridge to the Python sidecar
src/cleantext_studio/    Python document and intelligence modules
```

<!-- topic:limitations -->
## 現在の制限

- 構造を考慮した変換でも、完全な無損失やピクセル単位のレイアウト一致は保証しません。
- Web 版は一度に 1 ファイル、上限 20 MiB です。`.doc` と AI 改善には対応しません。
- Web 版の DOCX 読み込みでは Word 固有要素を簡略化する場合があります。数式は編集可能な OMML ではなくテキストで出力されます。
- デスクトップ版でバイナリ `.doc` を変換するにはローカルの LibreOffice が必要です。
- 編集可能な Word 数式にできるのは対応数式のみです。不正形式や未対応の数式は確認が必要です。
- 一部の文書要素は簡略化または省略される場合があります。診断と出力先アプリで重要な結果を確認してください。
- 任意の AI 改善にはユーザー自身のプロバイダー設定が必要で、利用料金が発生する場合があります。共通 API キーは提供していません。

<!-- topic:faq -->
## よくある質問

**無料ですか。アカウント登録は必要ですか。**

プロジェクトは MIT License で公開されています。Web 版もデスクトップ版も CleanText Studio のアカウント登録は不要です。

**AI や API キーは必須ですか。**

いいえ。クリーニングと変換は AI なしで利用できます。デスクトップ版の AI 改善を設定する場合のみ、自分のキーが必要です。

**ファイルはアップロードされますか。**

クリーニングと変換はローカルで処理され、Web 版もブラウザー Worker を使います。AI 改善を確認して送信した場合は、選択したテキストが設定先に送られます。

**Word ファイルや数式に対応していますか。**

両方の版で DOCX を扱えますが、保持できる内容は異なります。デスクトップ版は対応構造を保ち、認識できる数式を編集可能な Word 数式として出力できます。Web 版は Word 要素を簡略化する場合があり、数式はテキストです。バイナリ `.doc` にはデスクトップ版とローカル LibreOffice が必要です。

**Word のレイアウトが変わったのはなぜですか。**

Word には Markdown やブラウザー変換では表せないレイアウトやオブジェクトがあります。診断と[変換上の注意](docs/DOCUMENT_CONVERSION.md)を確認し、DOCX エディターで出力を確認してください。

**OS がダウンロードを警告するのはなぜですか。**

Windows パッケージは未署名で、macOS パッケージも未署名・未公証です。公式 Release から入手してチェックサムを照合し、OS の案内に従ってください。保護機能を無効にしないでください。

**言語やテーマは変更できますか。**

**Settings** で言語または **Light**、**Dark**、**System** を選びます。両クライアントに 12 言語と 3 種類のテーマがあります。

<!-- topic:contribute -->
## プロジェクトへの参加

コードを書かなくても参加できます。使ってみた感想や具体的な利用例、再現できる不具合、気になる翻訳を知らせてください。ドキュメントやローカライズの改善も大切な貢献です。

1. [既存の Issue](https://github.com/SiriZhao/CleanText-Studio/issues) と Pull Request を確認します。大きな変更は着手前に相談してください。
2. 不具合報告には、バージョン、OS、再現手順、期待した結果、実際の結果を[バグ報告フォーム](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml)に記載します。
3. 開発者は Fork し、目的を絞ったブランチで変更とテストを行い、Pull Request を送ります。
4. [CONTRIBUTING.md](CONTRIBUTING.md)、[開発ガイド](docs/DEVELOPMENT.md)、[翻訳ガイド](docs/TRANSLATION_GUIDE.md)を確認してください。

公開 Issue に個人文書、API キー、個人情報、未加工ログを添付しないでください。脆弱性は [SECURITY.md](SECURITY.md) の手順で非公開に報告してください。役立ったら[GitHub で Star](https://github.com/SiriZhao/CleanText-Studio)を付けて、必要とする人にプロジェクトを知らせてください。

<!-- topic:developer -->
## 開発者向け

デスクトップ版は Python 3.12 と PySide6、静的 Web 版は TypeScript、Vite、ブラウザー Web Worker を使用します。CI では Node.js 24.14.0 を固定しています。[開発ガイド](docs/DEVELOPMENT.md)、[アーキテクチャ](docs/ARCHITECTURE.md)、[文書変換](docs/DOCUMENT_CONVERSION.md)、[コントリビューション](CONTRIBUTING.md)から確認してください。

Windows で環境を作成してデスクトップアプリを起動する例：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

リポジトリのルートから Web 開発サーバーを起動します。

```sh
cd web
npm ci
npm run dev
```

主な検査コマンドは `ruff check .`、`mypy src`、`python -m pytest` です。`web/` では `npm test`、`npm run build`、`npm run e2e` を実行します。CI はローカライズ、固定されたクリーニング動作、変換回帰、依存関係のセキュリティ、対象プラットフォームのパッケージも検査します。対象環境や基準値はワークフローを確認してください。別 OS での検証をローカル実行から推測することはできません。

<!-- topic:license -->
## プロジェクト情報

CleanText Studio は [MIT License](LICENSE) で公開しています。開発の記録は[変更履歴](CHANGELOG.md)、脆弱性の報告方法は[セキュリティポリシー](SECURITY.md)、依存関係の表記は[サードパーティライセンス](THIRD_PARTY_LICENSES.md)と[通知](THIRD_PARTY_NOTICES.md)、配布物は [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases)をご覧ください。メンテナー：SiriZhao。不具合報告、ドキュメント改善、ローカライズの協力を歓迎します。
