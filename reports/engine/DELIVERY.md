# CleanText Studio 3.1.0-rc.1 本地交付记录

2026-12-17 · Windows x64 · `codex/document-engine` · **LOCAL_WINDOWS_CANDIDATE**

从干净的 `main` 提交 `3948d66` 开始。基线抽测为 Python 95 项、前端 55 项。首个生产检查点 `05f231d` 提供 Web 包，`7b5e2fe` 补入 wheel 许可和验证，`c360f02` 修复保留 Markdown 时的列表编号，作为最终 Windows 与自动化包的构建来源。Web 源码、WASM 源码及前端构建输入在这几个检查点间未变化。之后的文档、校验工具和实测记录单独提交。没有推送、创建公开标签、发布 Release 或更新线上站点。

## 先看什么

打开[实验笔记演示](../../docs/showcase.md)查看真实预览和五份可下载的 Word 产物。阅读[架构图](../../docs/architecture/structure-core.md)、[性能与工程案例](../../docs/ENGINEERING_CASE.md)、[中英文讲解材料](../../docs/PROJECT_STORIES.md)。[验收摘要](verification.json)和[校验和](SHA256SUMS.txt)用于机器复核。

3.0.0 的示例转换结果有 3 条公式却丢失了表格。候选版恢复出 3×3 表格，并将其中两条公式写入正确单元格。桌面实拍还暴露了保留 Markdown 时编号丢失的问题，修复后新增了文本、原生 Word 与安装版预览三层断言。合并、嵌套表格、超深公式、危险关系、受损压缩包和写出失败的预期可在[保真回归](../../tests/integration/test_native_docx_fidelity.py)中逐项核对。

## 如何运行

构建物位于工作区的 `dist/release/v3.1.0-rc.1/`，发行二进制未加入 Git。克隆者按[开发说明](../../docs/DEVELOPMENT.md)构建。Windows Setup 未签名，使用与正式版相同的 AppId。已有正式安装时应在干净测试机上试装，或用下方独立诊断流程。Setup 不注册 CLI。

在项目根目录运行以下 PowerShell 命令。首次安装依赖需要包索引或缓存。已安装的引擎可离线完成演示，不需要账户、API 密钥或本地模型。

```powershell
$rc = 'dist/release/v3.1.0-rc.1'
python scripts/check_engine_evidence.py --release $rc
py -3.12 -m venv build/demo-env
$python = 'build/demo-env/Scripts/python.exe'
& $python -m pip install -c requirements.lock -c requirements-mcp.lock "$rc/cleantext_studio-3.1.0rc1-py3-none-win_amd64.whl[mcp]"
& build/demo-env/Scripts/cts.exe inspect evaluation/showcase/field-notes.md
& $python -I scripts/showcase_automation.py --output build/demo-results
```

演示脚本要求新的输出目录。它从虚拟环境启动 CLI 和 MCP 客户端。将 `build/demo-env/Scripts/cts-mcp.exe` 的绝对路径填入[客户端配置](../../docs/AUTOMATION.md)。默认服务只接受内联文本，传入 `--root` 后仅开放指定目录中的受限文件名。输出拒绝覆盖。外部 Agent 的模型服务仍可能接收用户选择提供的内容。

离线 Web 包需要本地 HTTP 服务。以下命令只向回环地址提供专用目录。访问 [本地工作台](http://127.0.0.1:4328/CleanText-Studio/)，结束时按 Ctrl+C。

```powershell
python -m zipfile -e "$rc/CleanText-Studio-v3.1.0-rc.1-Web.zip" build/site/CleanText-Studio
python -m http.server 4328 --bind 127.0.0.1 --directory build/site
```

## 验收结果

| 检查 | 实际结果 |
| --- | --- |
| Python | 656 通过，0 失败，0 跳过。CI 指定核心范围覆盖率 92.31%，分包门槛全部通过。转换子集 13 项、94.21%，独立结构子集 7 项。子集不计入额外总数。 |
| Rust 与 Web | 独立引擎 8 项、宿主 5 项通过。引擎 rustfmt、Clippy 和结构基准门槛通过。Web 干净快照 npm ci、TypeScript、Vite、Vitest 77 项通过。 |
| 浏览器 | 对解压后的正式 Web 构建运行 Playwright，Chromium 23 项，Firefox、WebKit、移动 WebKit 各 22 项，共 89 通过。三组非 Chromium 跳过原有剪贴板用例。首次出现一次 WebKit 拖拽中间值读取，修复测试后全量重跑。另用上方 Python 静态服务器通过 Chromium 文档流程 3 项。 |
| Word 与自动化 | [官方 Python SDK 客户端联调](../showcase/automation/evidence.json)完成发现、清洗、检查、文件转换和路径拒绝。[协议测试](../../tests/test_automation_mcp.py)覆盖旧握手、非法参数和取消后继续服务。CLI 与 MCP 检查结果和清洗 UTF-8 一致。[打包 sidecar](../showcase/desktop/desktop.json)与 CLI 清洗一致。[Word 16.0](word.json)只读回查 5/5 通过。 |
| 产品与设置 | [升级后 WebView2](native-non-ai-acceptance.json)通过清洗、公式预览、列表、拖拽和键盘调节、Prompt 保存重开。首次编辑器出现用时 673 ms，仅一次观察。强制刷新期间记录两条 IPC 取消，页面和控制台错误均为 0。原生剪贴板未操作。 |
| 多语言与智能功能 | 12 份 README、12 个目录与 897 个基础键，版本、用户可见字符串、截图、冻结样本、Ruff 和 mypy 通过。Prompt Studio 的 152 个确定性用例通过，不涉及模型质量。更换服务商或地址会清除表单中的旧密钥，原系统凭据保留。 |
| 性能 | [交替测试](paired.json)每类 12 对，约 100 KiB 的表格密集、混合输入中位数分别下降 26.2% 和 20.1%。办公与单长行基本持平。完整基准包含顺序测试的退化、启动和内存数据。 |

### 复核运行命令

```sh
cargo fmt --check --manifest-path engine/Cargo.toml
cargo clippy --locked --all-targets --manifest-path engine/Cargo.toml -- -D warnings
cargo test --locked --manifest-path engine/Cargo.toml
cargo test --locked --release --manifest-path web/src-tauri/Cargo.toml
python -m pytest --junitxml=test-results.xml --cov=cleantext_studio.cleaners --cov=cleantext_studio.math --cov=cleantext_studio.document --cov=cleantext_studio.importers --cov=cleantext_studio.exporters --cov=cleantext_studio.i18n --cov-report=term --cov-report=json:coverage.json --cov-fail-under=85
python scripts/check_package_coverage.py coverage.json
python -m pytest -o addopts= tests/integration/test_document_conversion_v250.py --cov=cleantext_studio.converters --cov-report=term --cov-fail-under=90
python scripts/verify_cleaning_freeze.py
python scripts/evaluate_intelligence.py
python scripts/check_release_versions.py
python scripts/check_readme_quality.py
python scripts/check_engine_evidence.py
```

测试环境设置 `QT_QPA_PLATFORM=offscreen`。Web 在 `web/` 中运行 `npm test` 和 `npm run build`。本轮用 Vite preview 指向解压目录，设置 `PLAYWRIGHT_EXTERNAL_SERVER=1` 和对应的 `PLAYWRIGHT_PORT` 后执行 `node node_modules/@playwright/test/cli.js test --workers=3`。直接运行 `npm run e2e` 则会先重建。

## 安装与供应链

[生命周期结果](lifecycle.json)覆盖自选目录、默认目录、重装、Prompt Studio IndexedDB、受保护路径拒绝和恢复。[独立升级记录](diagnostic-upgrade-result.json)使用同一个随机 AppId 从本地重建的 3.0.0 升级到 RC，核对主程序与 Rust 库、启动和卸载。首次脚本强制停止宿主导致子进程仍持有文件。最终验证正常关窗并检查进程和文件锁，卸载未留下引擎运行库。测试夹具中的 Prompt 变量和模型文件保留。异常强杀与真实个人数据迁移不在这项结论内。

使用 Inno Setup 6 在两个版本的独立源码目录分别完成桌面构建。在旧版本中运行 `web/scripts/build-installer.ps1 -TestAppGuid ([guid]::NewGuid().ToString('D')) -OutputDirectory <诊断目录>`。把该目录与身份文件一起放到当前仓库 `.tmp/installer-fixtures/` 的新子目录。对照旧版的 BUILD-IDENTITY 和诊断 AppId 后，在新版本执行下方命令。

```powershell
./web/scripts/verify-installer-lifecycle.ps1 -PriorDiagnosticInstaller $priorDiagnosticSetup
```

正式 AppId 安装包已构建，未覆盖本机已有安装。[候选身份](BUILD-IDENTITY.json)与诊断包中主程序哈希一致，两个 Setup 本身哈希不同。Web、CLI/MCP 环境和 Python 声明依赖的 CycloneDX 文件分别包含 117、63 和 41 个组件，均经 schema 校验。它们覆盖的范围不同，不能相加或当作逐文件二进制清单。Rust 清单包含引擎 11 项及宿主跨平台依赖 469 项。引擎携带上游许可文本，宿主清单提供许可元数据。锁文件的 pip-audit 查询和 npm 生产依赖审计本次未报告已知漏洞，两者不覆盖所有运行时与 Rust 组件。

## 仍需实机验收

- Windows 正式 AppId 的直接安装升级、用户已有资料迁移、异常强杀恢复和代码签名。WebView2 预览与打包引擎导出分别验证，系统文件对话框未自动操作。
- macOS arm64 DMG、Linux x86_64 DEB、远端 CI、签名公证及线上部署。保留构建工作流，本次 Windows 环境没有执行这些平台。
- 本机缺少 LibreOffice，真实二进制 DOC 转换未实测。Word 回读没有评审分页、字体和编辑后另存。Web 对复杂合并表格及公式仍有子集限制。原始复杂 DOCX 经 Markdown 编辑投影后可能损失布局。
- 未使用用户密钥、第三方 Agent GUI、云模型、GGUF 或真实系统密钥库进行联调。模型推理与真实凭据持久化仍待验证。
