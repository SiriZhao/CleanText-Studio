# Windows 构建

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

正式发布时，macOS 和 Linux 产物由 `.github/workflows/unified-desktop-preview.yml` 在对应 runner 上构建。macOS 使用 ARM64 runner 生成 DMG，并保留历史 ZIP 分发格式。Linux 使用 Ubuntu 24.04 x86_64 runner 生成原生 `.deb`，并保留历史便携 `.tar.gz` 格式。

已发布下载统一使用 [GitHub 最新 Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest)。
