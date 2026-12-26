# 文档保存在哪里 · Where your documents go

[指南目录 / Guides](README.md) · [隐私 / Privacy](PRIVACY.md) · [AI 数据处理 / AI data](AI_PRIVACY.md)

## 在设备上处理文件

打开一份 Markdown 笔记，保留格式，导出为 Word。这些步骤可以在本机完成。只要使用普通清理和格式转换，就不需要模型或 API 密钥。网页初次加载需要访问站点，使用下载的离线包可在本机启动工作台。

| 环境 | 工作内容 | 换设备前 |
| --- | --- | --- |
| 桌面版 | 当前电脑上的应用数据和你选择的输出文件 | 导出文档，在另一台电脑上打开副本 |
| 网页版 | 当前浏览器配置中的站点数据和下载文件 | 清除站点数据或关闭隐私窗口前先导出 |
| CLI | 你指定的输入、输出目录和终端结果 | 核对输出路径及文件名 |
| 本地 MCP | 发给工具的文本或授权目录中的文件 | 检查客户端保存的会话，移除不再使用的目录授权 |

### 在浏览器和桌面之间继续工作

1. 导出一份保留结构的 Markdown 或 DOCX。需要保留标题和表格时，优先从原稿直接转换。
2. 在另一端打开一份副本。对照原文检查首尾段落、公式和合并单元格。
3. 如果只需要纯文本，再另存一份 TXT。纯文本不会保留原文档排版。

## Moving a document between workspaces

The Web and desktop workspaces store their state separately. Export the document before changing browsers, switching devices or clearing site data. For a table with equations, use Markdown or DOCX and check a copy in the destination app before discarding anything. A text export is useful for copying prose but discards visual layout.

- For an offline browser session, follow the [Web ZIP instructions](../web/README.md).
- For a reproducible comparison, try the [sample export](showcase.md) and [table checks](examples/tables.md).
- For file access from a local client, review [CLI and MCP permissions](AUTOMATION.md).

## 何时要检查网络设置 · When to review network access

选用云端服务前，确认提供商、请求内容和附件范围。连接其他客户端时，还要单独核对该客户端对工具输入、输出及会话的处理方式。

Review the selected provider, text and attachments before sending a request to a cloud model. A separate client can have its own retention and network settings even when it calls a local tool. See [provider settings](API_CONFIGURATION.md).
