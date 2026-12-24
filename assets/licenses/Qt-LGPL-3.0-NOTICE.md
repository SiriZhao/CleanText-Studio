# Qt and PySide6 LGPL distribution notice

The desktop application is built with PySide6 6.11.1 and Qt 6.11.1. These
components are offered by their upstream publishers under LGPL-3.0-only,
GPL-2.0-only, GPL-3.0-only, or a commercial license. CleanText Studio
distributes the dynamically linked, replaceable LGPL option. The project does
not rely on Qt Virtual Keyboard.

The selected LGPL-3.0-only license text in this distribution matches the
PySide 6.11.1 upstream file `LICENSES/LGPL-3.0-only.txt` at commit
`73fb12a067c2e8f7a464a310aaee2860fa2b64d2`. Its SHA-256 is
`da7eabb7bafdf7d3ae5e9f223aa5bdc1eece45ac569dc21b3b037520b4464768`.
PySide6, PySide6_Addons, PySide6_Essentials, and shiboken6 6.11.1 declare
`LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only`; this distribution elects the
LGPL option. The upstream PySide project README documents those alternatives.

The exact corresponding sources are available from their upstream release
archives and are identified here for users of every desktop package:

- Qt 6.11.1 source: https://download.qt.io/official_releases/qt/6.11/6.11.1/single/qt-everywhere-src-6.11.1.tar.xz
- Qt source SHA-256: https://download.qt.io/official_releases/qt/6.11/6.11.1/single/qt-everywhere-src-6.11.1.tar.xz.sha256
  Expected SHA-256: `252acef8c5ae68074d91cadba2ee4a83465051bbb970dd26e8f0daa0f3904e03`
- PySide 6.11.1 source at the verified upstream commit: https://github.com/pyside/pyside-setup/tree/73fb12a067c2e8f7a464a310aaee2860fa2b64d2
- PySide source archive at that commit: https://github.com/pyside/pyside-setup/archive/73fb12a067c2e8f7a464a310aaee2860fa2b64d2.tar.gz
- PySide 6.11.1 upstream LGPL text: https://github.com/pyside/pyside-setup/blob/v6.11.1/LICENSES/LGPL-3.0-only.txt

The build uses the unmodified PyPI PySide 6.11.1 wheels and does not patch Qt
or PySide source. Qt shared libraries and Python extension modules are
distributed as separate files in the application directory. Users can replace
those files with compatible builds from the corresponding sources and run the
application with the replacement libraries. No code signature or other
technical restriction is used to prevent replacement. The Qt source archive
checksum above was checked against Qt's official checksum file. Keep this
notice with each desktop release.

The application is dynamically linked. No code signature or other technical
restriction is used to prevent replacing the bundled Qt and PySide6 shared
libraries. This distribution notice does not include Qt, PySide, or their
contributors in the CleanText Studio copyright or grant.

This notice is engineering documentation and is not legal advice.
