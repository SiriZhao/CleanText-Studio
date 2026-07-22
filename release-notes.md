# CleanText Studio v1.6.0

CleanText Studio v1.6.0 introduces the Smart Document Structure Recovery
Engine. It turns the protected structures discovered during local cleanup into
one document tree used by preview and DOCX export.

## Highlights

- Adds a unified AST for headings, paragraphs, lists, quotations, code, tables,
  inline mathematics, display mathematics, links, and safe raw fallbacks.
- Recovers adjacent list items into a single structural list, preventing a
  source marker and Word automatic numbering from being emitted together.
- Shares protected formula/table data between the document preview and editable
  Word OMML export rather than parsing the source separately for each view.
- Extends the supported formula subset with `\partial`, `\overline`, and
  `\underline`; malformed expressions remain visible and are reported.

## Compatibility and privacy

- Non-math cleaning output remains protected by the v1.4.2 freeze baseline.
- Basic cleanup remains local. Optional AI optimization only calls a provider
  configured by the user.

## Windows packages

- **Setup** installs CleanText Studio for the current Windows user.
- **Portable** can be extracted and run without installation.

Verify a download with PowerShell:

```powershell
Get-FileHash .\CleanText-Studio-v1.6.0-Windows-x64-Portable.zip -Algorithm SHA256
```

## Known limits

- The supported LaTeX subset is deliberately safe. Unknown custom macros are
  retained as a whole-formula fallback and reported for review; they are not
  silently converted into partial Word equations.
- This release provides Windows packages only. macOS, Linux, and Android
  packages are not currently published.
