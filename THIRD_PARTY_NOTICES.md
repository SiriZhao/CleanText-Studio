# Third-party notices

Runtime dependency versions and license expressions are collected from the
locked build environment. Desktop packages contain a platform-specific runtime
inventory and the available upstream license texts under `licenses/`.

The Qt LGPL-3.0-only license text and distribution notice are included with
the source tree and copied into desktop packages. Exact corresponding source
archives and relinking materials must be verified for the final release.

One runtime package, `webencodings==0.5.1`, has declared `BSD` in its release
metadata but includes no license text in the wheel or source archive. Desktop
package generation stops until its exact license variant and text are
confirmed and included.

The workspace line icons are adapted from Lucide and Feather. See
[`assets/icons/LUCIDE-LICENSE.txt`](assets/icons/LUCIDE-LICENSE.txt) for the
distributed ISC and MIT notices.
