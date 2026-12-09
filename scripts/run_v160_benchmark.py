from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter

from audit_docx_math import audit
from check_docx_package import audit as audit_package
from check_table_integrity import source_table_shapes

from cleantext_studio.cleaners import clean_text
from cleantext_studio.exporters import export_docx_tree


def main() -> int:
    root = Path(__file__).parents[1]
    fixture = root / "tests/fixtures/v1.6.0/complex_multilingual_document.md"
    output = root / "dist/verification/document-tree-regression"
    output.mkdir(parents=True, exist_ok=True)
    source = fixture.read_text(encoding="utf-8")
    started = perf_counter()
    result = clean_text(source)
    elapsed_ms = (perf_counter() - started) * 1000
    assert result.document_tree is not None
    docx = output / "complex-multilingual-recovered.docx"
    export_docx_tree(result.document_tree, docx)
    compact_result = clean_text(
        "# Compact structure test\n\n1. First $x^2$\n2. Second\n\n"
        "| A | B |\n| --- | --- |\n| one | $E=mc^2$ |"
    )
    assert compact_result.document_tree is not None
    export_docx_tree(compact_result.document_tree, output / "compact-result.docx")
    math_audit = audit(docx)
    package_audit = audit_package(docx)
    report = {
        "characters": len(source),
        "elapsed_ms": round(elapsed_ms, 2),
        "tables": result.stats.tables_detected,
        "formulas": result.stats.formulas_detected,
        "headings": result.stats.headings_detected,
        "structure": result.structure_report,
        "docx_math_audit": math_audit,
        "docx_package_audit": package_audit,
        "source_table_shapes": source_table_shapes(source),
    }
    (output / "benchmark-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    table_shapes = source_table_shapes(source)
    (output / "source-summary.json").write_text(
        json.dumps(
            {
                "characters": len(source),
                "source_table_shapes": table_shapes,
                "elapsed_ms": round(elapsed_ms, 2),
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False))
    return 0 if math_audit["passed"] and package_audit["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
