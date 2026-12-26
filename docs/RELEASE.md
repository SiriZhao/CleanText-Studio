# 下载与校验 · Downloads and verification

[发行记录](../release-notes.md) · [v3.5.1 预告](release/v3.5.1.zh-CN.md) · [English preview](release/v3.5.1.en.md) · [所有历史版本](https://github.com/SiriZhao/CleanText-Studio/releases)

## v3.5.0

[正式发行页 / Stable release](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [在线工作台 / Web](https://sirizhao.github.io/CleanText-Studio/) · [SHA256SUMS.txt](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/SHA256SUMS.txt)

| 平台 / Platform | 桌面或 Web / App | Python 3.12 · CLI & MCP |
| --- | --- | --- |
| Windows x64 | [Setup.exe](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Windows-x64-Setup.exe) | [win_amd64.whl](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-win_amd64.whl) |
| macOS arm64 | [DMG](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-macOS-arm64.dmg) | [macosx_15_0_arm64.whl](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-macosx_15_0_arm64.whl) |
| Linux x86-64 · Ubuntu 24.04 | [DEB](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Linux-x86_64.deb) | [linux_x86_64.whl](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-linux_x86_64.whl) |
| Web | [离线归档 / Offline ZIP](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Web.zip) | [使用方法 / How to run](../web/README.md) |

需要命令行时请另行安装对应的 wheel，具体步骤见[自动化指南](AUTOMATION.md)。For command-line use, install the wheel separately. The desktop installer does not add `cts` to your PATH.

## 验证下载 · Check a download

下载同一发行页的 `SHA256SUMS.txt`。在下载文件所在目录执行适用于本机的命令，将输出与清单中同名文件的 SHA-256 逐位比较。Run the appropriate command in your download folder and compare the full hash with the matching filename in the same release.

**Windows · PowerShell**

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath .\CleanText-Studio-v3.5.0-Windows-x64-Setup.exe
```

**macOS**

```sh
shasum -a 256 CleanText-Studio-v3.5.0-macOS-arm64.dmg
```

**Linux**

```sh
sha256sum CleanText-Studio-v3.5.0-Linux-x86_64.deb
```

校验值用于核对文件是否匹配。Windows 安装包未签名，macOS 采用临时签名且未经公证。如来源或校验异常，请停止安装并参阅[安全说明](../SECURITY.md)。

A checksum verifies file integrity. The Windows installer is unsigned. The macOS application has an ad hoc signature and is not notarized. Stop if the source or checksum is unexpected and follow the [security policy](../SECURITY.md).

## 发行资料 · Release records

- [Windows](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-windows-installer-acceptance.json) · [macOS](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-macos-dmg-acceptance.json) · [Linux](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-linux-deb-acceptance.json)
- [中文说明](../release-notes.md) · [English notes](release/v3.5.0.en.md) · [许可与第三方通知](../THIRD_PARTY_LICENSES.md)
- [Windows 安装与升级 / Windows setup](WINDOWS.md) · [故障排查 / Troubleshooting](TROUBLESHOOTING.md)

按上表选择适合你的安装包、Web ZIP 或 wheel。校验值不一致时请停止安装并重新下载。Choose the named installer, Web ZIP or wheel for your platform. If the checksum differs, stop and download the file again.
