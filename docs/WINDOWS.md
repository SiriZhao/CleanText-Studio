# Windows 安装与升级 · Install and update on Windows

[下载与校验 / Downloads](RELEASE.md) · [故障排查 / Troubleshooting](TROUBLESHOOTING.md) · [安全反馈 / Security](../SECURITY.md)

## 安装前

1. 在系统的“设置 → 系统 → 系统信息”中确认系统类型。当前下载表提供 Windows x64 安装程序。
2. 从[正式下载表](RELEASE.md)选择 Windows 的 Setup 文件和同一发行版的 `SHA256SUMS.txt`。按表中的 PowerShell 示例核对文件名和完整校验值。
3. 先把重要文件导出一份副本，再退出正在运行的旧版本。保留先前可以正常打开的文件。

## 安装后

启动应用，在“设置与关于”核对版本和语言。打开[演示笔记](../evaluation/showcase/field-notes.md?plain=1)，保留 Markdown 格式并导出为新的 DOCX。确认三行三列的表格和公式可读后再处理自己的文件。

| 遇到的情况 | 下一步 |
| --- | --- |
| 系统提示无法确认发布者 | 请查看对应发行说明中的签名状态。来源或文件校验有疑问时停止安装，保留系统安全防护。 |
| 安装程序提示文件占用 | 先保存文档，退出所有应用窗口，再尝试安装。不要手动覆盖正在使用的文件。 |
| 安装后找不到 `cts` | 桌面安装包与命令行工具分别提供。按[自动化指南](AUTOMATION.md)安装对应的 Python 平台包。 |
| 需要卸载 | 在系统的“设置 → 应用 → 已安装的应用”中找到 CleanText Studio。先导出要保留的文件。 |

## English quick check

1. Choose Windows x64 in the [download table](RELEASE.md). Compare the full SHA-256 of the Setup file with the entry for that exact filename in the same release.
2. Export open work and quit the previous version. Run the installer only if you trust its origin and your system permits it. Check the release notes for publisher signing information.
3. Confirm the version under **Settings & About**. Try a [sample conversion](showcase.md) before opening important documents.

The desktop installer and command-line tools are separate downloads. For command-line use, install the matching wheel in a Python 3.12 environment. Keep older copies of important documents until you have checked the updated app.
