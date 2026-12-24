# 文档结构内核与宿主边界

本文记录 [v3.5.0 历史源码](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0)的实现。体验功能可直接使用[示例笔记](../showcase.md)。

## 一份输入如何变成可编辑的 Word 文档

```mermaid
flowchart TD
  UI[React workspace] -->|Desktop| T[Tauri 2 · path approval and cancellation]
  T -->|JSON Lines v1| S[Persistent Python sidecar]
  CLI[cts CLI] --> A[Automation service]
  MCP[cts-mcp · stdio] -->|bounded workers| A
  S --> P[SmartDocumentEngine / clean_text / DocumentConverter]
  A --> P
  P -->|text| N[Normalize prose and protect math and code]
  N -->|UTF-8 buffer| R[Rust cts-structure]
  R -->|ABI 1 · rows + source lines| B[TableData · runs · formula AST]
  B --> D[DocumentTree + validation]
  P -->|Word| X[ZIP and XML limits · DOCX and OMML adapter]
  X --> D
  D --> O[Native DOCX · Markdown · TXT · diagnostics]
  UI -->|Web| W[Worker · Markdown tokens]
  W --> V[Same Rust scanner compiled to WASM]
  V --> W
  W --> Y[KaTeX / docx · Markdown · TXT]
  UI --> U[Preview · marked + KaTeX]
  U --> V
```

3.0.0 的桌面清洗器先逐行检测表格，再把每一行转成受保护的块，最后重新分列。Web 有另一套规则。3.5.0 在 [Rust 源码](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/engine/src/lib.rs) 中实现共享扫描，删除 Python 的重复识别与合并流程。每个命中的区域直接构建一个表格块。Web 和桌面预览使用相同的 WASM 源码，桌面 sidecar、CLI 和 MCP 通过 [ctypes](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/src/cleantext_studio/document/tables/native.py) 调用本机库。

## 契约及算法

- `scan(&str)` 返回按源位置排序的非重叠区域。每个区域包含 `start`、`end`、`kind`、`rows`、`recovered`。行号从 0 开始，右端不含，按归一化后的 LF 计数。常规 Markdown 的第二行保留对齐标记。推断出的表格没有这行。CLI/MCP 返回的诊断位置从 1 开始。Python 的公式来源使用归一化文本上的 Unicode 码点范围，不应直接当成编辑器的 UTF-16 索引或原文件字节偏移。
- 扫描器逐行推进，跳过匹配长度的反引号或波浪号围栏。候选表格按结构和列数聚合。分列识别全角竖线、反斜杠转义、匹配长度的代码片段、成对数学定界符。常规行借用输入切片。只在需要解转义时构造新单元格。缺分隔线的 Markdown 需至少三行、两列、等宽且两侧均有边界。只补结构，从不推测缺失数值。
- 不规则的带边框行保留原始列。Python 按最大列数补空位、报告异常，Web 对不规则数据退回原文。TSV 保留末尾空单元格。空格对齐至少三行，要求短标签或数值列。Python 单独用 csv 解析具有稳定数值列的三行以上记录，用 HTML DOM 和坐标占用表处理跨行跨列。嵌套 HTML 导出、手工编辑后的复杂 Word 布局仍需检查。
- ABI 1 通过借用 UTF-8 输入和带 4 字节小端长度的 JSON 输出传输。输出由创建方释放，宿主必须在 finally 调用 `cts_free` 一次。WASM 版每次分配后重新读取 memory.buffer。单次输入上限 20 MiB，列数 1,024，候选单元格 250,000，序列化结果 40 MiB。空指针表示输入无效、超限或扫描失败。
- 文档内部对象继续使用 [DocumentTree](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/src/cleantext_studio/document/ast.py) 和 Formula AST。自动化接口的 [v1 输出](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/src/cleantext_studio/automation/contracts.py) 只投影可稳定交换的计数、形状、公式、诊断和文件引用。避免序列化含对象引用的整棵树。公式验证结果携带已解析 AST，可供保护和导出复用。
- 桌面把 DOCX 投影到 Markdown 供编辑。原生树直接往返与用户编辑投影的保真上限不同。Web 使用独立的 Markdown token、KaTeX 和 OMML 子集，尚未统一所有公式解析与合并表格能力。复杂版式优先复核桌面输出。

## 生命周期与证据

桌面普通文档与智能功能分进程，Tauri 只允许获批文件句柄和限定请求。请求期限覆盖整段响应流，避免进度帧无限续期。sidecar 限制活动队列，收尾检查取消后再原子替换。MCP 的独立工作进程可取消，只有父进程能提交输出。详见 [自动化说明](../AUTOMATION.md)。

添加算法时先在 [共享样本](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/evaluation/showcase/regions.json) 写明预期，再跑原生、WASM、DOCX XML 和客户调用。样本判定与实测耗时分开记录。见 [现场演示](../showcase.md)。
