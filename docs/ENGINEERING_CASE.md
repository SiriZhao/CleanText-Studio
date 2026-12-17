# 一张丢失分隔线的表格，如何暴露三层问题

[实验笔记](../evaluation/showcase/field-notes.md)只有 360 字节。它的表头下缺少一行分隔符，第一行读数是含竖线的代码，模型列里有嵌套分式和根式。用 3.0.0 转到 Word，XML 中可以找到三条公式，却找不到表格。默认清洗也只统计到一条公式。在这个案例中，单独验证公式数量会漏掉数据与模型之间的对应关系。

## 处理过程

1. **识别区域。** [Rust 扫描器](../engine/src/lib.rs)先排除代码围栏，再找连续的候选行。转义、定界数学、行内代码决定哪些竖线可以划分列。缺分隔线时要求双侧边框、至少三行、至少两列且宽度一致。只补表示结构的分隔线。对无法判断的单元格保持原文。TSV 保留末列空值，CSV 引号规则及 HTML 合并由桌面适配器处理。
2. **绑定语义。** 旧清洗器识别数据行后重新合并表格块。新路径直接以区域建立表格块，按单元格保留公式和行内内容。对长串折行按组拼接，合并时同步保留行号和数学对象。先后两次实机检查还发现，保留 Markdown 时编号被解析器取走。现在文本投影恢复列表前缀，Word 编号交给段落样式，防止重复编号。
3. **检查产物。** [桌面 DOCX 适配器](../src/cleantext_studio/document/adapters/docx.py)通过文档树保留 Word 单元格、合并关系与公式。原生 Word 和 Markdown 编辑稿可以表达的结构不同，编辑投影后要重新验证。浏览器用同一份 Rust 源码生成 WASM，通过 Worker 和预览组件调用，公式导出仍使用独立的 KaTeX 和 OMML 子集。[分层图](architecture/structure-core.md)说明两条路径在哪里分开。
4. **从不同入口交叉验证。** [基线](../reports/engine/structure-before.json)与[候选](../reports/engine/structure-after.json)分别得到 0 和 1 张表。候选有 9 个原生单元格，清洗能定位 3 个公式。再用 [Word 本机回读](../reports/engine/word.json)检查 5 份产物，分式和成对上下标都在预期单元格。代码中的美元符号不增加公式数。这份样本只检查所列结构，不能据此推断开放文档集的准确率。

## 为什么先迁移扫描

[旧版 profile](../reports/engine/before-profile.txt)在重复混合输入中记录了 356 次表格解析及约 144 ms 的整表重组累计时间。[新版 profile](../reports/engine/after-profile.txt)去掉了重组阶段。公式解析入口调用从 2,492 次降到 1,780 次。两次 profile 总调用数分别约 296 万和 185 万。分析器本身会改变耗时，嵌套调用的累计时间不能相加。

区域扫描有明确输入和小型结果，能用相同语料独立验证。Python 通过 ctypes 读取一次 UTF-8 扫描结果，TypeScript 从 WebAssembly 内存读取同一 ABI。两边都需要释放结果，JSON 编解码有实测成本。保留 Python 文档树及 Office 适配器能复用已有合并单元格和 OMML 语料。桌面复用常驻进程。CLI 和 MCP 直接调用相同应用服务，MCP 单独隔离可取消的作业。这样可以用同一份输入定位跨层差异。

## 实测

2026-12-17，Windows 11 x64，Core Ultra 7 255H，16 个逻辑处理器，约 32 GiB 内存。源码使用 Python 3.12.10，Rust 1.100.1，Node 24.14.0。旧版从 `3948d66` 重建，新版桌面来自 `c360f02`。所有性能负载均为[可公开复现的合成文本](../scripts/benchmark_product_cleaning.py)，重复片段会受单次请求内复用的影响。

### 两个常驻打包引擎的交替实验

[原始样本与二进制哈希](../reports/engine/paired.json)记录每类输入预热一次后 12 对串行调用，交替使用旧版先和新版先。计时从写入已编码的 JSON Lines 到解析最终响应，包含进程通信，不含启动、请求编码和界面渲染。每对及每次预热都核对清洗后 UTF-8 内容的 SHA-256。单位为毫秒。

| 约 100 KiB 输入 | 3.0.0 中位数 | RC 中位数 | 耗时降低 | 旧版 / RC P95 | RC 更快的对数 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 表格密集 | 583.99 | 430.90 | 26.2% | 733.28 / 534.28 | 12/12 |
| 多语混合 | 380.52 | 303.86 | 20.1% | 499.06 / 346.38 | 12/12 |
| 连续断行 | 158.83 | 138.99 | 12.5% | 219.87 / 188.61 | 10/12 |
| 公式密集 | 509.20 | 482.29 | 5.3% | 628.01 / 556.34 | 9/12 |
| 办公段落 | 171.56 | 170.20 | 0.8% | 214.54 / 196.08 | 7/12 |
| 单长行 | 143.16 | 143.02 | 0.1% | 153.28 / 151.28 | 7/12 |

办公段落和单行差异接近噪声。12 次时最近秩 P95 等于该组最大值，样本不足以代表线上尾延迟。整条路径的提升包含结构恢复、去重与清洗优化，不能全部归因于 Rust。

### 分层结果与代价

- [表格扫描前](../reports/engine/structure-before.json)与[扫描后](../reports/engine/structure-after.json)各 15 次。102,384 字节中 711 张表的行范围哈希、行列数一致。Python 检测入口中位数从 23.17 降至 4.00 ms，包含 FFI 和 Python 结果构造。混合文本中的 356 张表从 9.24 降至 4.10 ms。示例转 DOCX 并解包核对 XML 从 36.63 增至 40.64 ms，新增表格结构。整个结构脚本的进程峰值工作集从 61.9 增至 63.8 MiB。
- [清洗前](../reports/engine/clean-before.json)和[清洗后](../reports/engine/clean-after.json)各 7 次，6 类输入乘以 2 种大小，12 组文本输出哈希一致。顺序测量里长行 142.32 → 158.29 ms，办公段落 176.46 → 186.15 ms。交替实验未复现同量级的端到端退化。单独的 Python 清洗开销仍值得继续跟踪。
- [源码桥接前](../reports/engine/bridge-before.json)和[桥接后](../reports/engine/bridge-after.json)的 100 KiB 混合文本从 368.58 增至 411.05 ms。[打包前版](../reports/engine/packaged-before.json)和[打包新版](../reports/engine/packaged-after.json)同一输入从 539.18 降至 424.37 ms。两组均顺序执行 9 次，包含编码。运行顺序、CPU 频率和系统负载可能干扰单轮比较，因此增加上面的交替实验。打包进程首次 health 各测一次，1,384 → 1,449 ms，未证明冷启动改善。
- [客户端实测](../reports/engine/clients.json)中 Chromium 159 加载的 WASM 为 70,743 字节。第一次扫描表格含加载为 37 ms，随后 15 次中位数 1.5 ms，验证 711 个区间。计时包含浏览器绑定的 JSON 转换，未包含 UI 绘制。CLI 使用 Python 3.12.14 和安装后的 wheel，每批新进程顺序转换同一份笔记的 8 个副本。5 批的中位数为 1.119 秒，即每秒约 7.15 份小文档。独立校验全部 40 份输出，校验时间不计入吞吐。

## 复现

先按[开发说明](DEVELOPMENT.md)准备 Python 环境、Rust 库和 Web 构建。以下命令从同一 Python 环境读取两个版本，输出放入新目录。旧版来自 Git 快照，不需要切换当前分支。

```sh
python -c "from pathlib import Path; Path('build/compare').mkdir(parents=True,exist_ok=True)"
git archive --format=zip -o build/compare/base.zip 3948d66 src scripts web/src-tauri/python
python -m zipfile -e build/compare/base.zip build/compare/base
python scripts/benchmark_structure.py build/compare/base/src build/compare/structure-before.json --runs 15
python scripts/benchmark_structure.py src build/compare/structure-after.json --runs 15 --gate
python scripts/benchmark_product_cleaning.py build/compare/base/src build/compare/clean-before.json --sizes 10240 102400 --runs 7 --profile build/compare/before.txt
python scripts/benchmark_product_cleaning.py src build/compare/clean-after.json --sizes 10240 102400 --runs 7 --profile build/compare/after.txt
python build/compare/base/scripts/benchmark_product_bridge.py build/compare/bridge-before.json --runs 9
python scripts/benchmark_product_bridge.py build/compare/bridge-after.json --runs 9
python scripts/benchmark_clients.py build/compare/clients.json
```

最后一条需要已安装的 CLI、MCP 和 Playwright Chromium。复测打包结果时，分别在两个完整源码目录中运行 `python web/src-tauri/build_sidecar.py`，在 Windows 取各自的 `web/src-tauri/binaries/cleantext-engine-x86_64-pc-windows-msvc.exe`，保留相邻运行库。在 PowerShell 将两个可信的绝对路径分别赋给 `$old` 和 `$new`。

```powershell
python scripts/benchmark_product_bridge.py build/compare/packaged-before.json --engine $old --runs 9
python scripts/benchmark_product_bridge.py build/compare/packaged-after.json --engine $new --runs 9
python scripts/benchmark_paired.py $old $new build/compare/paired.json --pairs 12
```

CI 的结构门槛检查表数、9 个单元格、公式 XML、扫描中位数低于 150 ms、示例转换及核验低于 2 秒。时间上限用于捕获明显退化。性能评审仍需在同一台机器上同时比较语义、内存和耗时。
