from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).parents[2] / "web"


def test_web_workspace_is_self_contained_and_has_core_surfaces() -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "src" / "App.tsx").read_text(encoding="utf-8")
    platform = (ROOT / "src" / "platform.ts").read_text(encoding="utf-8")
    worker = (ROOT / "src" / "worker.ts").read_text(encoding="utf-8")
    cleanup_worker = (ROOT / "src" / "clean-worker.ts").read_text(encoding="utf-8")
    cleanup = (ROOT / "src" / "browser-clean.ts").read_text(encoding="utf-8")
    conversion = (ROOT / "src" / "conversion.ts").read_text(encoding="utf-8")
    exporter = (ROOT / "src" / "docx-export.ts").read_text(encoding="utf-8")
    package = (ROOT / "package.json").read_text(encoding="utf-8")
    assert 'src="https://' not in html
    assert '<div id="root"></div>' in html
    assert 'src="/src/main.tsx"' in html
    assert "function Workspace(" in app and 'mode === "convert"' in app
    assert "createPlatformAdapter" in app and "aria-label" in app
    assert "handleConversion" in worker
    assert "validateDocxArchive" in conversion and "convertToHtml" in conversion
    assert "generateDocx" in exporter and "generateDocx" in conversion
    assert '"doc"' in conversion and '"docx"' in conversion and '"md"' in conversion
    assert 'new Worker(new URL("./clean-worker.ts"' in platform
    assert 'new Worker(new URL("./worker.ts"' in platform
    assert "postMessage(cleanBrowserText(" in cleanup_worker
    assert "export function cleanBrowserText(" in cleanup
    assert '"docx": "9.16.1"' in package
    assert '"react":' in package and '"@vitejs/plugin-react":' in package
    assert '"test": "vitest run"' in package


def test_pages_workflow_publishes_the_web_directory() -> None:
    workflow = (Path(__file__).parents[2] / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
    assert "upload-pages-artifact" in workflow
    assert "path: web/dist" in workflow
    assert "npm ci" in workflow
    assert "deploy-pages" in workflow
