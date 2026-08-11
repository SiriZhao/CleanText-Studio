# 发布

更新 `src/cleantext_studio/version.py` 和 CHANGELOG，运行全部检查及 `scripts/build_windows.ps1`，检查 ZIP/Setup/SHA256，提交后创建并推送对应 `v*` 标签。Release workflow 校验并在 Windows runner 安装 Inno Setup、重跑测试、构建和发布附件。下载后应复核 SHA256 和无 Python 环境启动。

## 发布一致性记录

- Release 文案中的测试数和覆盖率必须以最终 GitHub Actions CI 日志为准；v2.1.0 最终为 `465 passed` / `89.12%`。
- local build 与 GitHub Actions release build 的 Setup/Portable SHA256 可能不同，因为二者是独立 PyInstaller/Inno Setup 构建，包含宿主路径、时间戳等非确定性元数据；应分别用各自 `SHA256SUMS.txt` 校验，不代表 checksum failure。v2.1.0 不承诺 bit-for-bit reproducible build。
- SBOM 由 `scripts/build_sbom.py` 从 `requirements.lock` 生成，并在序列化前把 `cleantext-studio` root component 的 direct dependencies 写入 CycloneDX dependency graph；脚本会执行 schema 校验和引用校验，不 suppress CycloneDX warning。
- v2.1.0 的三平台构建由 `.github/workflows/ci.yml` 和 `.github/workflows/release.yml` 在真实 Windows、macOS、Linux runner 上执行。macOS 产物由 `scripts/package_posix.py` 打包为 `.zip`，Linux 产物为 `scripts/package_posix.py` 生成的 `.tar.gz`。
