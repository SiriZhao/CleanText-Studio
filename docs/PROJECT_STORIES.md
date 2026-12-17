# CleanText Studio · 从损坏的表格到可编辑的 Word 公式

[中文](#中文) · [English](#english) · [现场演示 / Live demo](#demo)

打开[实验记录原文](../evaluation/showcase/field-notes.md)、[浏览器预览](../reports/showcase/web-field-notes.png)和[实际导出的 Word 文件](../reports/showcase/web-field-notes.docx)。第一条记录有三列。最后一列里还有一个竖线。读完这三份文件，就能判断处理器有没有在错误的位置切开数据。

## 中文

### 简历要点

以下是 3.1.0-rc.1 的项目成果。个人简历可选择自己实际参与、能现场解释的部分。

- 在 Windows 11 上交替运行两个版本的打包引擎，每类预热后测 12 对。约 100 KiB 表格密集和混合合成文本的清洗中位耗时分别降低 26.2% 和 20.1%，逐次核对输出哈希。[对照数据](../reports/engine/paired.json)和[成本分析](ENGINEERING_CASE.md)包括没有明显收益的用例。
- 用 Microsoft Word 16.0 只读回查来自 Web、桌面引擎、CLI 和 MCP 的 5 份 DOCX。每份均识别出 3×3 原生表和 3 条公式，2 条位于预期单元格。[回读记录](../reports/engine/word.json)不覆盖版式评审。

- 将表格区域识别与分列提取为独立 Rust 库，桌面通过本机动态库调用，浏览器运行同源 WASM。以[共享语料](../evaluation/showcase/regions.json)验证跨端行范围、列数和恢复标记。
- 以文档树和公式 AST 保留支持的 Word 结构，覆盖合并单元格内的嵌套公式、代码与链接。通过[编辑、导出、重新导入测试](../tests/integration/test_native_docx_fidelity.py)核对合并关系、公式层级与正文顺序。
- 为桌面文档引擎提供批量 CLI 与本地 stdio MCP 服务。用[官方 SDK 客户端测试](../tests/test_automation_mcp.py)验证新旧协议连接、真实文件转换、越界路径拒绝和取消后的服务恢复。

### 30 秒介绍

CleanText Studio 解决的是从聊天、网页复制资料后，表格和公式很难继续编辑的问题。这份笔记缺了表头分隔线，代码里又有竖线。共享的 Rust 扫描器识别出三列，转换器把公式写成可编辑的 Word 对象。现场可以让命令行和 Agent 分别处理同一份笔记，再打开文件检查公式的位置。

### 约两分钟技术解说

先看 [Field notes](../evaluation/showcase/field-notes.md)。表格第一条记录中，分式的分母里嵌着根式，旁边单元格的代码是 `a|b`。直接按竖线切分，这一行会多出一列。文末的 Python 字符串又包含 `$not_math$`，它必须原样保留。

旧版桌面和浏览器各有一套表格判断逻辑。现在两端从同一份 Rust 源码构建扫描器。它跳过围栏代码，识别成对的数学和行内代码定界符，再根据连续行的边界与列数判断能不能补分隔线。这个样本满足恢复条件，诊断指向第 5 行。把最后一条数据删掉后，只剩两行，扫描器就没有足够证据自动补表。

迁移边界选在表格区域。桌面已有能描述行列合并和公式层级的 Python 文档树，可以继续复用。浏览器拿到相同的区域后交给 Markdown 解析器处理。要判断两端在哪些情况下结果一致，先拿同一份语料比较区域，再分别检验输出文件。

演示时，命令行直接转换一次，清洗后再转一次，然后让本地 MCP 客户端转换原文。脚本逐份打开 DOCX，要求表格是三行三列，公式总数是三，且根式位于第一条数据第二列的分母里。还可以比较三份文件里的链接。默认纯文本清洗只保留链接文字，直接转换能保留可点击地址。这个差异说明了为什么导出前要明确用户想保留哪些信息。

### 深入讨论

| 可以追问的问题 | 可打开的代码和证据 |
| --- | --- |
| 扫描器怎样减少复制，哪些成本仍然存在？ | [Rust 分列](../engine/src/lib.rs)用 `Cow` 借用常规单元格，解转义时构造字符串。[ABI](../engine/src/ffi.rs)仍需编码 JSON，宿主需要解码并释放输出。[Web 适配器](../web/src/structure.ts)在分配后重新取得内存视图，以应对 WASM 内存增长。 |
| 为什么要检查嵌套关系？ | 即使公式总数一致，根式也可能跑到分子或别的单元格。[验收脚本](../scripts/showcase_automation.py)先定位行列，再检查 `m:f/m:den/m:rad`。另一个[原生 Word 用例](../tests/integration/test_native_docx_fidelity.py)会修改跨行跨列单元格中的文字，再检验公式、链接和合并状态。 |
| 谁能提交 Agent 的输出？ | [服务端](../src/cleantext_studio/automation/server.py)默认只接受文本。显式授权目录后，工作进程仍只写临时目录，父进程在取消检查后[提交文件](../src/cleantext_studio/automation/files.py)。同名竞争只能有一个写入者成功。 |
| 局部提速能否代表用户等待时间？ | [基准脚本](../scripts/benchmark_structure.py)分别测区域检测、完整样本清洗、转换加 XML 复核。比较同机同输入的中位数和尾延迟前，先核对输入哈希与结构结果。区域检测包含 Python 适配开销，桌面冷启动需要单独测量。 |

## English

### Résumé material

These bullets describe the 3.1.0-rc.1 project. Select the parts you worked on and can demonstrate.

- Measured 26.2% and 20.1% lower median cleaning latency on table-heavy and mixed synthetic inputs of about 100 KiB. The [experiment](../reports/engine/paired.json) alternated two packaged Windows engines for 12 pairs per case and checked every output hash. Office prose and long lines showed little change.
- Opened five outputs from the Web, desktop engine, CLI and MCP in [Word 16.0](../reports/engine/word.json). Each had one native 3×3 table and three equations, two in the expected cells. The read-only check covers document structure.

- Extracted table detection and cell splitting into a Rust library used through a native desktop adapter and WebAssembly in the browser. Checked boundary decisions against a [shared corpus](../evaluation/showcase/regions.json).
- Preserved supported Word structures through a document tree and formula AST. Added [round-trip checks](../tests/integration/test_native_docx_fidelity.py) for edits inside merged cells containing nested equations, links and code.
- Exposed the desktop processing services through a batch CLI and a local stdio MCP server. Exercised discovery, legacy initialization, conversion, path rejection and cancellation using the [official SDK client](../tests/test_automation_mcp.py).

### 30-second introduction

CleanText Studio helps people turn copied notes into editable documents. In this example, a table is missing its header separator and a code snippet contains a vertical bar. A shared Rust scanner recovers three columns. The Word exporter creates editable equations inside the cells. You can run the same input through the CLI and a local agent, then inspect the files to see where each equation landed.

### Two-minute walkthrough

Look at the first data row in [Field notes](../evaluation/showcase/field-notes.md). A fraction has a square root in its denominator. The next cell contains the code `a|b`. Splitting on every vertical bar would create an extra column. Farther down, a Python string contains `$not_math$`. Those dollar signs must survive as code.

Desktop and Web used to make their own decisions about where tables started and ended. Both now build a scanner from the same Rust source. It skips fenced code, recognizes paired delimiters inside cells and checks the shape of consecutive rows. Here the evidence supports recovering the missing separator. A diagnostic points to line 5. Remove the last data row and the remaining two lines fall below the threshold for automatic recovery.

The scanner returns table regions. That boundary lets the desktop keep its Python document tree, including merge coordinates and equation structure. The browser feeds the regions into a Markdown parser. Shared tests compare the regions, and separate checks cover each exporter.

For the demo, the CLI converts the original, then converts a cleaned copy. An MCP client converts the original again. The script opens all three Word files and checks for a three-by-three table and three equations. It also verifies that the radical sits inside the denominator in the correct cell. Compare the links, too. Default plain-text cleanup keeps the label, while direct conversion preserves the clickable URL. That distinction matters when choosing how to prepare an editable document.

### Technical follow-ups

| Question | Evidence to walk through |
| --- | --- |
| Where do copies still occur? | [Rust](../engine/src/lib.rs) borrows ordinary cell slices with `Cow`. Unescaping can allocate. The [ABI](../engine/src/ffi.rs) serializes JSON, which the host decodes before releasing the buffer. The [Web adapter](../web/src/structure.ts) refreshes memory views after allocations that can grow WASM memory. |
| What could an equation count miss? | A radical could move to another cell or the numerator. The [verifier](../scripts/showcase_automation.py) selects a specific cell and checks `m:f/m:den/m:rad`. A separate [native DOCX test](../tests/integration/test_native_docx_fidelity.py) edits a merged cell and checks the equation, hyperlink and merge state on reimport. |
| What if an agent cancels mid-conversion? | The [server](../src/cleantext_studio/automation/server.py) accepts inline text by default. With an explicit directory grant, a worker writes to scratch space. The parent checks cancellation before [publishing](../src/cleantext_studio/automation/files.py). A completed commit stays in place. |
| How much does faster scanning help the full workflow? | The [benchmark](../scripts/benchmark_structure.py) separates region detection, sample cleanup and conversion with XML verification. Compare input hashes and structural results before comparing timings. Detection includes the Python adapter. A desktop cold start is a separate measurement. |

<a id="demo"></a>

## 现场演示 / Live demo

从仓库根目录开始，使用已激活的 Python 3.12 虚拟环境、Rust stable 和本机链接器。首次安装需要下载依赖。每次演示选择新的空输出目录。详见[开发说明](DEVELOPMENT.md)和[自动化接口](AUTOMATION.md)。

Start in the repository root with an active Python 3.12 virtual environment, stable Rust and a native linker. Initial setup downloads dependencies. Use a fresh output directory for each run. See [setup](DEVELOPMENT.md) and [automation](AUTOMATION.md).

```sh
python -m pip install -e ".[dev,mcp]" -c requirements.lock -c requirements-mcp.lock
cts inspect evaluation/showcase/field-notes.md
python scripts/showcase_automation.py --output build/interview
cts inspect build/interview/agent.docx
```

打开 `build/interview/evidence.json`，对照 `direct.docx`、`cleaned.docx`、`agent.docx`。检查 `0.025 mg`、`a|b` 和公式位置。要在编辑器中演示，可按[工作台步骤](showcase.md)修改读数后重新导出。

Open `build/interview/evidence.json` alongside `direct.docx`, `cleaned.docx` and `agent.docx`. Check `0.025 mg`, `a|b` and the equation locations. Follow the [workspace walkthrough](showcase.md) to edit the reading and export again.

**复核算法和接口 / Check the scanner and the interfaces**

```sh
cargo test --locked --manifest-path engine/Cargo.toml
python -m pytest -o addopts="" tests/document/tables/test_structure_core.py tests/integration/test_native_docx_fidelity.py tests/test_automation.py tests/test_automation_mcp.py
python scripts/benchmark_structure.py src build/interview-benchmark.json --gate
```

**浏览器复现 / Run the browser case** · Node.js 24

```sh
rustup target add wasm32-unknown-unknown
cd web
npm ci
npm test -- src/structure.test.ts
npx playwright install chromium
npm run e2e -- document-pipeline.spec.ts --project=chromium
```

[浏览器测试](../web/e2e/document-pipeline.spec.ts)验证预览、下载和重新导入。合成样本只证明所检查的结构。浏览器的公式与合并表格支持范围、桌面编辑后重新解析的限制见[架构说明](architecture/structure-core.md)。

The [browser test](../web/e2e/document-pipeline.spec.ts) checks preview, download and reimport. The synthetic example establishes the structures it checks. See the [architecture notes](architecture/structure-core.md) for browser equation and merge support, and for the limits of reparsing edited desktop projections.
