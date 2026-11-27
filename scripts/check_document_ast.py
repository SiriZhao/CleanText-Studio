from __future__ import annotations

import json
from pathlib import Path

from cleantext_studio.cleaners import clean_text


def main() -> int:
    fixture = Path("tests/fixtures/v1.6.0/complex_multilingual_document.md")
    result = clean_text(fixture.read_text(encoding="utf-8"))
    assert result.document_tree is not None
    report = result.structure_report
    assert report["table"] == result.stats.tables_detected
    assert report["inline_math"] + report["math_block"] >= 13
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
