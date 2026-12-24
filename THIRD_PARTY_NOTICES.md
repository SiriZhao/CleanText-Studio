# Third-party notices

Runtime dependency versions and license expressions are collected from the
locked build environment. Desktop packages contain a platform-specific runtime
inventory and the available upstream license texts under `licenses/`.

For builds that include Qt and PySide6 under the LGPL, keep both the
[LGPLv3](assets/licenses/LGPL-3.0-only.txt) and [GPLv3](assets/licenses/GPL-3.0-only.txt)
texts with the [Qt distribution notice](assets/licenses/Qt-LGPL-3.0-NOTICE.md).
That notice links to the corresponding sources and explains how to replace
compatible shared libraries. Check the inventory included with your download.

One runtime package, `webencodings==0.5.1`, has declared `BSD` in its release
metadata but includes no license text in the wheel or source archive. The [BSD-3-Clause text](assets/licenses/webencodings-0.5.1-BSD-3-Clause.txt) is preserved alongside the [versioned notices](THIRD_PARTY_LICENSES.md).

The workspace line icons are adapted from Lucide and Feather. See
[`assets/icons/LUCIDE-LICENSE.txt`](assets/icons/LUCIDE-LICENSE.txt) for the
distributed ISC and MIT notices.
