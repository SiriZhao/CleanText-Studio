# 第三方通知 / Third-party notices

请结合[组件声明](THIRD_PARTY_NOTICES.md)、[许可材料](assets/licenses/)和所下载版本随附的许可文本核对第三方条款。可选模型和运行时各自适用上游条款。

See the [component notices](THIRD_PARTY_NOTICES.md), [license materials](assets/licenses/) and the notices bundled with your download. Optional models and runtimes have separate terms.

[图标与组件声明 / Component notices](THIRD_PARTY_NOTICES.md) · [Qt & PySide6](assets/licenses/Qt-LGPL-3.0-NOTICE.md) · [LGPL 3.0](assets/licenses/LGPL-3.0-only.txt) · [GPL 3.0](assets/licenses/GPL-3.0-only.txt) · [CPython](assets/licenses/CPython-3.12-LICENSE.txt) · [webencodings](assets/licenses/webencodings-0.5.1-BSD-3-Clause.txt)

For Qt and PySide6 builds distributed under LGPLv3, retain both [LGPLv3](assets/licenses/LGPL-3.0-only.txt) and [GPLv3](assets/licenses/GPL-3.0-only.txt) with the [corresponding source and replacement instructions](assets/licenses/Qt-LGPL-3.0-NOTICE.md). These texts supplement the public documentation. Historical installers are unchanged.

## Historical packaging notes · v3.5.0

CleanText Studio is distributed under the [MIT License](LICENSE). Runtime
dependencies retain their upstream licenses and copyright notices. Consult the
runtime license inventory and Python CycloneDX SBOM for package versions.

The current locked Windows x64 runtime closure contains 41 Python
distributions. Build and test tools in the lock are excluded from the runtime
SBOM.

The locked `webencodings==0.5.1` release declares BSD on PyPI. Its upstream
`SimonSapin/python-webencodings` tag `v0.5.1` supplies the complete BSD-3-Clause
text, preserved at `assets/licenses/webencodings-0.5.1-BSD-3-Clause.txt`.

CleanText Studio selects the LGPL-3.0-only option declared by the locked Qt and
PySide6 components. The license text at `assets/licenses/LGPL-3.0-only.txt`
matches the PySide 6.11.1 upstream tag by SHA-256. The Qt-specific distribution
notice at `assets/licenses/Qt-LGPL-3.0-NOTICE.md` identifies the exact Qt and
PySide corresponding source archives, verifies the Qt source checksum, and
describes the separately replaceable runtime libraries.

The PyInstaller packaging spec filters Virtual Keyboard module and plugin
files. The Windows release check rejects any remaining package path containing
`virtualkeyboard`. The final bundle still needs platform-specific inspection.

The runtime package builder uses the vendored notice only for the exact locked
`webencodings==0.5.1` release; an unexpected version still requires its own
license evidence.
