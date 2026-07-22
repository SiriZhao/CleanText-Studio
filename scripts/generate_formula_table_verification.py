"""Generate repeatable v1.5.3 formula/table DOCX verification artefacts."""

from __future__ import annotations

import json
from pathlib import Path

from audit_docx_math import audit

from cleantext_studio.cleaners import clean_text
from cleantext_studio.exporters import DocxRenderer


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    fixture = root / "tests" / "fixtures" / "formula_table" / "mirror_of_data_v153.md"
    output = root / "dist" / "verification" / "math-v1.5.3"
    output.mkdir(parents=True, exist_ok=True)
    source = fixture.read_text(encoding="utf-8")
    result = clean_text(source)
    document = output / "mirror-of-data-cleaned.docx"
    renderer = DocxRenderer()
    exported = renderer.render(result.blocks)
    exported.save(document)
    audit_report = audit(document)
    (output / "document-xml-audit.txt").write_text(
        json.dumps(audit_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (output / "math-index-input.md").write_text(source, encoding="utf-8")
    report = {
        "text_blocks": sum(block.table is None and block.math is None for block in result.blocks),
        "tables": result.stats.tables_detected,
        "formulas": result.stats.formulas_detected,
        "complex_math_blocks": result.stats.complex_math_blocks_detected,
        "native_omml": renderer.formulas_as_omml,
        "fallback_formulas": renderer.formulas_as_text,
        "xml_audit_passed": audit_report["passed"],
    }
    (output / "formula-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False))
    return 0 if audit_report["passed"] and renderer.formulas_as_text == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
