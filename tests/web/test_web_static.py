from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).parents[2] / "web"


def test_web_workspace_is_self_contained_and_has_core_surfaces() -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    script = (ROOT / "src" / "main.ts").read_text(encoding="utf-8")
    worker = (ROOT / "src" / "worker.ts").read_text(encoding="utf-8")
    conversion = (ROOT / "src" / "conversion.ts").read_text(encoding="utf-8")
    exporter = (ROOT / "src" / "docx-export.ts").read_text(encoding="utf-8")
    package = (ROOT / "package.json").read_text(encoding="utf-8")
    assert 'src="https://' not in html
    assert "fileInput" in html and "targetFormat" in html
    assert 'type="module" src="src/main.ts"' in html
    assert "handleConversion" in worker
    assert "validateDocxArchive" in conversion and "convertToHtml" in conversion
    assert "externalFileAccess: false" in conversion
    assert "generateDocx" in exporter and "generateDocx" in conversion
    for name in ("stripMarkdown", "textToMarkdown"):
        assert name in conversion
    assert "navigator.clipboard" in script
    assert "Files stay in your browser" in html
    assert "new Worker" in script and "DecompressionStream" not in script
    assert '"docx": "9.16.1"' in package
    assert '"test": "vitest run"' in package


def test_pages_workflow_publishes_the_web_directory() -> None:
    workflow = (Path(__file__).parents[2] / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
    assert "upload-pages-artifact" in workflow
    assert "path: web/dist" in workflow
    assert "npm ci" in workflow
    assert "deploy-pages" in workflow
