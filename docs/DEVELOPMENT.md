# 开发

> 本页记录 [v3.5.0 历史源码](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0)的构建方式。请先下载或检出该标签，再从源码根目录执行命令。当前默认分支仅提供发行资料、使用指南和示例。

## 3.5.0 从源码开始

准备 Python 3.12、Node 24、Rust stable 和本机链接器。先创建并激活独立虚拟环境。在 Windows 使用 MSVC 和 WebView2。源码安装由 Hatch 构建 Rust 动态库，前端构建钩子把相同内核编译为 WASM。修改 Rust 后重新执行构建脚本，重启已加载动态库的进程。

```sh
rustup target add wasm32-unknown-unknown
python -m pip install -e ".[dev,mcp]" -c requirements.lock -c requirements-mcp.lock
python scripts/build_structure.py
cargo test --locked --manifest-path engine/Cargo.toml
python scripts/verify_cleaning_freeze.py
python scripts/benchmark_structure.py src build/structure.json --gate
python scripts/showcase_automation.py --output build/automation
python -m pytest
cd web
npm ci
npm test
npm run build
npx playwright install chromium firefox webkit
npm run e2e
python src-tauri/build_sidecar.py
npm run tauri:build -- --no-bundle
```

首次运行需要下载依赖。自动化演示每次使用新的空目录。Web 预览可用 `npm run dev`。Windows 上在 web 目录运行 `./scripts/build-installer.ps1`，依赖 Inno Setup 6。正式 AppId 已注册时请使用独立的诊断安装包和 `verify-installer-lifecycle.ps1`。构建平台、兼容范围与证据见[发行说明](release/v3.5.0.en.md)。[协议与配置](AUTOMATION.md)包含命令行和本地服务示例。

## Python 桌面端与核心

### 验证交付物

在项目根目录运行 `python -m pip wheel --no-deps --wheel-dir build/wheels .` 生成当前平台 wheel。在独立环境中按[自动化说明](AUTOMATION.md)安装，确保 IDE 不通过 `PYTHONPATH` 指向开发源码。检查 `python -c "import cleantext_studio as c; print(c.__file__)"` 指向该环境的 site-packages。然后执行以下命令。

```sh
python scripts/showcase_automation.py --output build/wheel-demo
python scripts/verify_packaged_engine.py web/src-tauri/target/release/cleantext-engine.exe build/frozen-demo
python scripts/check_engine_evidence.py
```

第二条适用于已构建的 Windows Tauri 发行目录。第三条核对随仓库保存的历史样本，需要 Python 3.12，无须安装 Word。它不代替重新构建和运行。见[基准复现方法](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/docs/ENGINEERING_CASE.md)及[候选版验收](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/reports/engine/DELIVERY.md)。

### 旧版界面

使用 Python 3.12，按上方命令准备依赖。旧版 PySide6 入口为 `python -m cleantext_studio.main`。版本单一来源为 `src/cleantext_studio/version.py`。清洗规则和残留检测位于 `cleaners`，会话与块模型位于 `models`，导入导出彼此隔离。核心回归使用项目配置的覆盖率门槛。

Windows 下将核心覆盖率套件与 GUI 套件分开运行。GUI 脚本会为每个 `tests/gui` 模块启动独立 Python 进程，并保存逐模块日志和汇总 JSON，避免 Qt 进程在汇总退出时异常终止影响已通过的断言结果。

```powershell
.\.venv\Scripts\python -m pytest -q --ignore=tests/gui
$guiRun = Get-Date -Format "yyyyMMdd-HHmmss"
.\.venv\Scripts\python scripts/run_gui_tests_isolated.py --output-dir ".tmp\gui-tests-$guiRun"
```

## React Web 与 Tauri 2 桌面端

使用 Node.js 24、Rust stable、Windows WebView2 和 MSVC。浏览器项目位于 `web/`，桌面壳位于 `web/src-tauri/`，Python Sidecar 仍调用仓库内已有的清理和文档转换核心。

```powershell
cd web
npm ci
npm run typecheck
npm test
npm run build
npm run e2e
```

在仓库根目录的 Python 虚拟环境安装开发依赖后，从 `web/` 构建目标平台的 Sidecar，再运行桌面端。

```powershell
python src-tauri/build_sidecar.py
npm run tauri:dev
npm run tauri:build
```

Sidecar 必须在目标操作系统的原生 runner 上构建。`.github/workflows/unified-desktop-preview.yml` 生成预览包。推送带注释的 v3.5.0 标签后，`.github/workflows/release.yml` 构建并验证三个桌面安装包与 Web 归档。Windows 使用 Inno Setup 的 x64 配置。
