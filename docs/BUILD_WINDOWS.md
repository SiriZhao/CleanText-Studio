# Windows 构建

v3.0.0 当前是未发布源码候选版。Windows x64 候选安装包使用 Inno Setup，正式资产名只作为候选计划格式记录。安装生命周期和平台验收完成前，不应把候选文件名当作已发布下载。

## 构建 v3.0.0 Windows 候选安装包

在 Windows 10/11、Node.js 24、Rust stable、Python 3.12 和 WebView2 环境中，从 `web/` 执行以下步骤。

```powershell
npm ci
python src-tauri/build_sidecar.py
npm run typecheck
npm run build:desktop
npm run tauri:build -- --no-bundle
./scripts/build-installer.ps1 -BuildLabel 3.0.0
```

脚本需要 Inno Setup 6，并生成 Windows x64 Inno Setup EXE。x64 portable ZIP 仍保留在候选计划中。macOS ARM64 DMG、历史 ZIP、Linux x86_64 Ubuntu 24.04 `.deb`、历史便携 `.tar.gz` 和 Web ZIP 由各自平台流程生成，不能用 Windows 构建替代验证。

SBOM 由 `scripts/build_sbom.py` 生成，包含 root component 的 direct dependency graph，并在生成后进行 schema 与依赖引用校验。

发布候选时，macOS 和 Linux 产物由 `.github/workflows/unified-desktop-preview.yml` 在对应 runner 上构建。macOS 使用 ARM64 runner 生成 DMG，并保留历史 ZIP 分发格式。Linux 使用 Ubuntu 24.04 x86_64 runner 生成原生 `.deb`，并保留历史便携 `.tar.gz` 格式。

已发布下载统一使用 [GitHub 最新 Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest)。
