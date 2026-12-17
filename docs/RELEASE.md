# 发布

[v3.5.0 发行页](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) 提供安装包、Web 归档、平台 wheel、构建清单和 SHA256 校验值。构建与验收记录见 [Release 工作流](https://github.com/SiriZhao/CleanText-Studio/actions/workflows/release.yml)。

## v3.5.0 桌面安装包

| 平台 | 发行格式 | 资产文件名 |
| --- | --- | --- |
| Windows x64 | Inno Setup EXE | `CleanText-Studio-v3.5.0-Windows-x64-Setup.exe` |
| macOS arm64 | DMG | `CleanText-Studio-v3.5.0-macOS-arm64.dmg` |
| Linux amd64（Ubuntu 24.04） | Debian 安装包 | `CleanText-Studio-v3.5.0-Linux-x86_64.deb` |

从 v3.0.0 起，桌面发行仅提供标准安装包。旧版的便携包和归档可在 [GitHub 历史发行版](https://github.com/SiriZhao/CleanText-Studio/releases) 中查找。

Web 工作台继续在线提供，发行同时附离线 Web 归档 `CleanText-Studio-v3.5.0-Web.zip`。以上即 v3.5.0 的实际发行资产名。参阅 [中文发行说明](../release-notes.md) 或 [English release notes](release/v3.5.0.en.md)。

## 发布前验收

- 运行 `python scripts/check_release_versions.py`，核对 Python、Web、Tauri 和安装器的版本元数据。
- 在目标系统上验证三个正式安装包的全新安装、启动、升级、卸载和重装，检查旧数据迁移、用户数据与模型保留、快捷方式、文件关联和权限。
- 验证在线 Web 工作台和离线 Web 归档。文本清理和文档转换先做离线验证，模型下载与原生二进制上的 AI 推理另行验收。
- 核对真实浏览器截图和引用路径，运行 `python scripts/check_readme_quality.py` 和 `python scripts/check_screenshot_quality.py`。
- 从最终 CI 或构建记录核对测试数、覆盖率、SHA256 和资产清单，并记录 Windows 签名与 macOS 签名和公证状态。

Windows 发行包为未签名的 Inno Setup 安装器，由 CI 在原生 runner 上构建并完成安装生命周期验收；测试覆盖使用随机诊断 AppId 的隔离 fixture。

发布维护者按现有工作流核对最终资产和验收记录后发布。

## 发布一致性记录

- Release 文案中的测试数和覆盖率必须以最终 GitHub Actions CI 日志为准；v2.1.0 最终为 `465 passed` / `89.12%`。
- local build 与 GitHub Actions release build 的 Setup/Portable SHA256 可能不同，因为二者是独立 PyInstaller/Inno Setup 构建，包含宿主路径、时间戳等非确定性元数据；应分别用各自 `SHA256SUMS.txt` 校验，不代表 checksum failure。v2.1.0 不承诺 bit-for-bit reproducible build。
- SBOM 由 `scripts/build_sbom.py` 从 `requirements.lock` 生成，并在序列化前把 `cleantext-studio` root component 的 direct dependencies 写入 CycloneDX dependency graph；脚本会执行 schema 校验和引用校验，不 suppress CycloneDX warning。
- v2.1.0 的三平台构建由 `.github/workflows/ci.yml` 和 `.github/workflows/release.yml` 在真实 Windows、macOS、Linux runner 上执行。macOS 产物由 `scripts/package_posix.py` 打包为 `.zip`，Linux 产物为 `scripts/package_posix.py` 生成的 `.tar.gz`。
