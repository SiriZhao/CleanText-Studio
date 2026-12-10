# API 配置

AI 智能优化是可选功能。v3.0.0 在“设置和关于”中管理云端 BYOK 配置与本地模型。桌面安装与模型运行时的平台验收证据已随发行记录存档。

新增配置名称、提供商、Base URL、Model 和自己的 API Key。支持 OpenAI、DeepSeek、Anthropic Claude、OpenAI 兼容接口及本地兼容模型。模型名可手动输入，不依赖远程模型列表。

Provider 变化会联动默认 Base URL 和推荐模型：OpenAI 使用 `https://api.openai.com/v1`，DeepSeek 使用 `https://api.deepseek.com`，Anthropic 使用 `https://api.anthropic.com`，本地兼容接口使用 `http://localhost:11434/v1`。自定义地址会保留，可点击“恢复默认”。模型可编辑，也可异步获取；失败不影响手动输入。

API Key 默认保存到操作系统凭据服务，也可选择仅本次会话使用。配置 JSON 不包含密钥。HTTP 只用于 localhost、127.0.0.1 或 ::1，本地以外端点必须使用 HTTPS。测试连接可能产生少量用量，实际 Token 和费用以提供商账单为准。

本地模型下载和运行时获取在“设置和关于 → AI 与模型”中单独操作。模型加载后可在本机运行，不需要把文本发送到云端。下载、取消、失败重试和跨平台运行状态的验收记录见 v3.0.0 发行材料。
