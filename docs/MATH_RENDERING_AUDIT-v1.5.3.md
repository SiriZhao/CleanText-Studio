# Math rendering audit — v1.5.3

## Scope

The v1.5.2 failure mode was not a single unsupported command.  Mixed prose,
tables, and display formulae crossed several independently string-based paths:
the cleaner could preserve a formula while a table cell flattened it before the
DOCX renderer saw it.

## Audited path and v1.5.3 controls

| Stage | Previous risk | v1.5.3 control |
| --- | --- | --- |
| Candidate detection | prose and an un-delimited equation could remain one text run | `MathDetector` emits bounded regions for explicit and high-confidence bare math |
| Cleanup protection | formula protection had no explicit validation state | `FormulaShield` preserves tokenized math and attaches `FormulaValidation` |
| AST parsing | multiline `aligned` separators could be treated as literal backslashes | aligned/align/gather environments become structural matrix rows |
| Table parsing | cells were flattened into strings | `TableCellData` retains raw source, cleaned text, inline runs, and explicit line breaks |
| DOCX rendering | cell renderer rediscovered formulas from a flat string | DOCX consumes structured cell runs and writes native OMML into real Word tables |
| Failure handling | parse failures could degrade silently | malformed source is retained with `[公式解析失败]` and a warning instead of deletion |

## Release gate

`tests/formula_table/test_formula_table_v153.py` covers the 13 published
formulae in eight contexts each (104 structural cases), including delimiters,
un-delimited Chinese and English prose, lists, tables, and display blocks. The
DOCX audit rejects supported LaTeX command residue from `word/document.xml`.

The supplied multilingual *Mirror of Data* benchmark was also executed against
the parser: 20 Markdown tables and 39 formula runs were retained, and its
exported `word/document.xml` contained 36 native OMML objects with no supported
LaTeX residue.

## Known boundary

Only the documented safe LaTeX subset is converted to editable OMML. Unknown
or malformed syntax remains recoverable with an explicit warning rather than
being silently rewritten or deleted.
