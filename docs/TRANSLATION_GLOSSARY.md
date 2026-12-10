# CleanText Studio terminology

Keep product names, file extensions, commands, URLs, provider names, and code
identifiers unchanged. Translate concepts according to their role in the
interface rather than treating all document structure as decoration.

| English term | Meaning |
| --- | --- |
| Source text | Original content shown before cleanup. |
| Cleaning settings | Options that affect processing without changing the source. |
| Cleaning result | The processed text or document shown for review. |
| Cleaning preset | A named set of cleanup options. |
| Preview mode | A structured view of document elements such as headings, tables, links, and formulas. |
| Markdown markers | Syntax characters such as `#`, `**`, and backticks. |
| Paragraphs and line breaks | Options that define how wrapped source lines form paragraphs. |
| Headings and lists | Document structure that may need to remain intact. |
| Math formulas | Formula content protected during cleanup and converted when supported. |
| Export Word | Write a structured `.docx` file. Keep `Word` unchanged. |
| Local-first | Normal processing takes place on the user's device. |
| Bring your own key (BYOK) | The user supplies and controls a provider API key. |
| Portable version | An extracted ZIP application that runs without installation. |
| Installer | A Windows Setup executable with installation support. |
| AI Writing | The v3.0.0 workspace name; localize with the shipped interface label and keep "AI Writing" in parentheses on first mention. |
| Prompt Studio | The v3.0.0 workspace name; localize with the shipped interface label and keep "Prompt Studio" in parentheses on first mention. |
| Diff review | Presenting AI results as reviewable changes before applying them. |
| Token budget | The configured token ceiling for one assembled prompt. |
| Assertion | A mechanical check (for example `contains:`, `json`, `maxLength:`) on an assembled prompt; keep the operator syntax verbatim. |
| Revision | A saved version of a prompt or template inside Prompt Studio. |
| Agent-ready Markdown | The deterministic conversion preset; translate the role, keep the preset id `agent-ready` in code contexts. |
| Sidecar | The Python companion process of the desktop app; commonly kept as a loanword. |
| Local model | An inference model downloaded to and run on the user's machine. |
