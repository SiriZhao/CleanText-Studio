# 开发

## Python 桌面端与核心

使用 Python 3.12，执行 `pip install -e ".[dev]"`。旧版 PySide6 入口为 `python -m cleantext_studio.main`。版本单一来源为 `src/cleantext_studio/version.py`。清洗规则和残留检测位于 `cleaners`，会话与块模型位于 `models`，导入导出彼此隔离。核心回归使用项目配置的覆盖率门槛。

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

Sidecar 必须在目标操作系统的原生 runner 上构建。macOS 和 Linux 发行构建由 `.github/workflows/unified-desktop-preview.yml` 运行，不能用 Windows 构建结果代替跨平台验证。Windows v3.0.0 安装包使用 Inno Setup 的 x64 配置。v3.0.0 的原生构建与安装生命周期验收已通过，证据随发行记录存档。
