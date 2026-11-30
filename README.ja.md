<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio ロゴ"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>人と AI エージェントのための、オープンソース文書・Markdown ワークスペース。</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिंदी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">MIT ライセンス</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Web ワークスペースを開く</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">デスクトップ版をダウンロード</a> · <a href="docs/USER_GUIDE.md">ユーザーガイド</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [最新リリース](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![CleanText Studio のデスクトップワークスペース](assets/screenshots/current/locale-main-ja.png)

CleanText Studio は、コピーした文章や作業中の文書を、構造を保った Markdown、TXT、Word ファイルに整えるアプリです。デスクトップ版では文書のクリーニングと変換を一通り行えます。Web 版ではブラウザー内でファイルを処理し、書き出せます。

<!-- topic:why -->
## CleanText Studio を使う理由

- コピーした文章や AI 生成の下書きを整えながら、見出し、リスト、表、コード、リンク、対応する数式を保ちます。
- Markdown、TXT、DOCX を相互に変換し、診断情報を確認できます。Agent-ready Markdown プリセットでは指示やコードをそのまま残せます。
- 書き出す前に結果を確認できます。デスクトップ版では、ローカルにインストールした LibreOffice を使って旧形式のバイナリ DOC も読み込めます。

<!-- topic:features -->
## 主な機能

- **テキストクリーニング：** Markdown 記号、段落、URL、断片的な操作ラベルの扱いを調整できます。
- **文書構造：** 共通の文書ツリーで、見出し、リスト、表、結合セル、リンク、対応する Word 数式をプレビューと書き出しに引き継ぎます。
- **形式変換：** Markdown、TXT、DOCX の入出力に対応します。対応する数式は編集可能な Word 数式として出力できます。完全に保持できない要素は診断に表示され、確認が必要な場合があります。
- **任意の AI 改善：** 自分の API キーでプロバイダーを設定し、送信前に内容を確認できます。AI の提案がローカルの結果を自動で置き換えることはありません。
- **インターフェース：** アラビア語 RTL を含む 12 言語と、ライト、ダーク、システム連動のテーマに対応します。

<!-- topic:desktop -->
<!-- topic:web -->
## デスクトップ版と Web 版

| 機能 | デスクトップ | Web |
| --- | --- | --- |
| 入出力 | Markdown、TXT、DOCX | Markdown、TXT、DOCX |
| バイナリ `.doc` | ローカルの LibreOffice が必要 | 非対応 |
| 一括変換 | ファイルキュー | 1 ファイルずつ |
| クリーニング | 構造を扱うフル機能 | ブラウザー内のクリーニング |
| ファイル上限 | システムの利用可能なリソースによる | 1 ファイルあたり 20 MiB |
| Word の構造 | ネイティブ表、対応する結合セルと OMML 数式 | Word 固有の要素を簡略化する場合があります。数式はテキストで表現します |
| AI 改善 | 任意の BYOK プロバイダー | 非対応 |
| 言語とテーマ | 12 言語、ライト・ダーク・システム | 12 言語、ライト・ダーク・システム |

Web 版はブラウザーの Web Worker 内で文書を処理し、ファイルをアップロードしません。形式ごとの対応範囲と制限は[変換ガイド](docs/DOCUMENT_CONVERSION.md)をご覧ください。

<!-- topic:download -->
## ダウンロードとクイックスタート

[Web ワークスペース](https://sirizhao.github.io/CleanText-Studio/)はインストール不要です。デスクトップ版は [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest) から入手できます。

- Windows x64 インストーラーとポータブル ZIP
- macOS Apple Silicon ZIP
- Linux x86_64 tar.gz
- オフライン利用向け Web ZIP

リリース **v2.5.5-r1** のパッケージは改訂版です。アプリのバージョンは **2.5.5** のままで、元の `v2.5.5` タグの資産とは別です。同じリリースページから `SHA256SUMS.txt` を取得し、ファイルのハッシュを照合してください。Windows 版は未署名です。macOS 版も未署名で、公証されていません。

ソースから開発する場合は Python 3.12 を使用します。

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
## プライバシー

テキストのクリーニングと文書変換はローカルで実行します。Web 版のファイルはブラウザー内にとどまります。デスクトップ版の任意 AI 改善では、ユーザーが選んだテキストを確認して送信を承認した後、設定済みのプロバイダーに送ります。送信先での取り扱いは各プロバイダーのポリシーに従います。対応環境では API キーを OS の資格情報ストアに保存できます。セッション中だけ保持する設定もあり、通常の設定 JSON には保存しません。詳しくは [AI とプライバシー](docs/AI_PRIVACY.md)をご覧ください。

<!-- topic:developer -->
## 開発者・コントリビューター向け

デスクトップ版は Python と PySide6、静的 Web 版は TypeScript、Vite、ブラウザー Worker で構成されています。コアは `src/cleantext_studio/`、Web のソースは `web/src/` にあります。[開発ガイド](docs/DEVELOPMENT.md)、[アーキテクチャ](docs/ARCHITECTURE.md)、[コントリビューションガイド](CONTRIBUTING.md)をご覧ください。

`ruff check .`、`mypy src`、`python -m pytest` で検査します。`web/` では `npm ci`、`npm test`、`npm run build`、`npm run e2e` を実行します。

<!-- topic:license -->
## プロジェクト情報

[MIT ライセンス](LICENSE)で公開しています。[変更履歴](CHANGELOG.md)、[セキュリティポリシー](SECURITY.md)、[サードパーティライセンス](THIRD_PARTY_LICENSES.md)、[サードパーティ告知](THIRD_PARTY_NOTICES.md)もご確認ください。バグ報告、範囲を絞った修正、ドキュメントや翻訳の改善を歓迎します。
