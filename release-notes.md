# CleanText Studio v2.5.5, revision 1

The application version remains **2.5.5**. Packages labeled `v2.5.5-r1` are built from the separately annotated revision tag; the original `v2.5.5` tag and its assets are unchanged. Each package's `BUILD_MANIFEST.json` identifies the exact source commit.

- **Desktop:** File conversion is now a main-window workspace with paired source and result cards. Navigating between conversion, cleanup, AI, and settings preserves document state.
- **Desktop and Web:** A compact Settings workspace separates interface language and theme. Both follow the system by default and remember explicit selections. The redundant brand header is gone.
- **Web:** The browser workspace supports the same 12 interface languages, including Arabic RTL. Cleanup results export locally as UTF-8 TXT, structured Markdown, or Word DOCX. About & help explains browser limitations and links to current desktop packages.

Legacy binary `.doc` conversion requires the desktop app and a local LibreOffice installation. The Web preview displays LaTeX as text. Windows installers are unsigned. macOS packages are unsigned and not notarized. Verify downloads with `SHA256SUMS.txt`.
