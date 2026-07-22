from __future__ import annotations

import json
import posixpath
import re
import sys
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from lxml import etree

REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
SUPPORTED_LATEX = re.compile(
    r"\\(?:frac|sqrt|sum|prod|int|partial|text|mathrm|mathbf|mathcal|hat|bar|vec|"
    r"overline|underline|top|cdot|times|cap|cup|nabla|infty)\b"
)


def audit(path: Path) -> dict[str, object]:
    missing_targets: list[str] = []
    with ZipFile(path) as archive:
        names = set(archive.namelist())
        required = {"[Content_Types].xml", "_rels/.rels", "word/document.xml"}
        missing_required = sorted(required - names)
        for name in names:
            if name.endswith(".xml") or name.endswith(".rels"):
                etree.fromstring(archive.read(name))
        document_xml = archive.read("word/document.xml").decode("utf-8")
        rel_name = "word/_rels/document.xml.rels"
        if rel_name in names:
            relationships = etree.fromstring(archive.read(rel_name))
            for relation in relationships.findall(f"{{{REL_NS}}}Relationship"):
                if relation.get("TargetMode") == "External":
                    continue
                target = relation.get("Target", "")
                resolved = posixpath.normpath(posixpath.join("word", target))
                if resolved not in names:
                    missing_targets.append(resolved)
    document = Document(path)
    table_shapes = [(len(table.rows), len(table.columns)) for table in document.tables]
    report = {
        "path": str(path),
        "package_entries": len(names),
        "missing_required": missing_required,
        "missing_relationship_targets": sorted(set(missing_targets)),
        "paragraphs": len(document.paragraphs),
        "tables": len(document.tables),
        "table_shapes": table_shapes,
        "omml_nodes": document_xml.count("<m:oMath"),
        "placeholder_residue": document_xml.count("CTSMATH"),
        "supported_latex_residue": SUPPORTED_LATEX.findall(document_xml),
    }
    report["passed"] = not any(
        (
            missing_required,
            missing_targets,
            report["placeholder_residue"],
            report["supported_latex_residue"],
        )
    )
    return report


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
        "dist/verification/v1.6.0/complex-result.docx"
    )
    report = audit(path)
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
