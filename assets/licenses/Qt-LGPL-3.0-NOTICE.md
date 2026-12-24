# Qt and PySide6 distribution notice

This notice applies to builds and Python environments that include Qt 6.11.1
and PySide6 6.11.1. The v3 desktop interface uses Tauri and a system WebView.
Check the inventory of your download to see which libraries are included.
Qt Virtual Keyboard is excluded.

For these Qt and PySide components, CleanText Studio uses the LGPL-3.0-only
option. Keep both [LGPLv3](LGPL-3.0-only.txt) and [GPLv3](GPL-3.0-only.txt)
with this notice when redistributing the libraries.

## Upstream texts and sources

The selected LGPL-3.0-only license text in this distribution matches the
PySide 6.11.1 upstream file `LICENSES/LGPL-3.0-only.txt` at commit
`73fb12a067c2e8f7a464a310aaee2860fa2b64d2`. Its SHA-256 is
`da7eabb7bafdf7d3ae5e9f223aa5bdc1eece45ac569dc21b3b037520b4464768`.
PySide6, PySide6_Addons, PySide6_Essentials, and shiboken6 6.11.1 declare
`LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only`. This distribution elects the
LGPL option. The upstream PySide project README documents those alternatives.

The exact corresponding sources are available from their upstream release
archives listed below:

- Qt 6.11.1 source: https://download.qt.io/official_releases/qt/6.11/6.11.1/single/qt-everywhere-src-6.11.1.tar.xz
- Qt source SHA-256: https://download.qt.io/official_releases/qt/6.11/6.11.1/single/qt-everywhere-src-6.11.1.tar.xz.sha256
  Expected SHA-256: `252acef8c5ae68074d91cadba2ee4a83465051bbb970dd26e8f0daa0f3904e03`
- PySide 6.11.1 source at the verified upstream commit: https://github.com/pyside/pyside-setup/tree/73fb12a067c2e8f7a464a310aaee2860fa2b64d2
- PySide source archive at that commit: https://github.com/pyside/pyside-setup/archive/73fb12a067c2e8f7a464a310aaee2860fa2b64d2.tar.gz
- PySide 6.11.1 upstream LGPL text: https://github.com/pyside/pyside-setup/blob/v6.11.1/LICENSES/LGPL-3.0-only.txt

The accompanying [GPLv3 text](GPL-3.0-only.txt) comes from the
[same PySide commit](https://github.com/pyside/pyside-setup/blob/73fb12a067c2e8f7a464a310aaee2860fa2b64d2/LICENSES/GPL-3.0-only.txt).
Its SHA-256 is `8ceb4b9ee5adedde47b31e975c1d90c73ad27b6b165a1dcd80c7c545eb65b903`.

## Replacement and debugging

The project uses unmodified upstream wheels. In a Python environment, back
up your files, install compatible replacement builds of PySide6, shiboken6
and their shared Qt libraries together in a separate virtual environment
with the same Python ABI, then run the application in that environment.
For a build that bundles the libraries, back up the installation and replace
the corresponding shared library files in the PySide6 runtime directory
with compatible builds from the sources above.

CleanText Studio does not restrict modifying these libraries or reverse
engineering to debug such modifications. The project’s MIT license leaves
the rights of Qt, PySide and their contributors intact.
