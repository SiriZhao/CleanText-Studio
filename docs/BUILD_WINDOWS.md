# Windows 构建

> 本页记录 [v3.5.0 历史源码](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0)的构建方式。请先下载或检出该标签，再从源码根目录执行命令。当前默认分支仅提供发行资料、使用指南和示例。

Windows x64 安装包使用 Inno Setup，发行资产名为 `CleanText-Studio-v3.5.0-Windows-x64-Setup.exe`。

## 构建 v3.5.0 Windows 安装包

在 Windows 10/11、Node.js 24、Rust stable、Python 3.12 和 WebView2 环境中，从 `web/` 执行以下步骤。

```powershell
rustup target add wasm32-unknown-unknown
npm ci
python src-tauri/build_sidecar.py
npm run typecheck
npm run build:desktop
npm run tauri:build -- --no-bundle
./scripts/build-installer.ps1 -BuildLabel 3.5.0
```

脚本需要 Inno Setup 6。桌面发行自 v3.0.0 起不再提供便携包。GitHub Actions 的 `.github/workflows/release.yml` 在各目标平台生成 Windows 安装器、macOS arm64 DMG、Ubuntu 24.04 x86_64 DEB，并单独打包 Web ZIP。

SBOM 由 `scripts/build_sbom.py` 生成，包含 root component 的 direct dependency graph，并在生成后进行 schema 与依赖引用校验。

`.github/workflows/unified-desktop-preview.yml` 用于检查三个平台的预览构建。正式安装包、平台 wheel 和校验值见[发行说明](RELEASE.md)。旧版桌面 ZIP 和 `.tar.gz` 仅在历史发行版中提供。

已发布下载统一使用 [GitHub 最新 Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest)。
