import { describe, expect, it } from "vitest";
import { handleConversion, stripMarkdown, textToMarkdown } from "./conversion";
import { htmlToMarkdown, sanitizeDocumentHtml } from "./document-html";
import { validateDocxArchive } from "./zip-safety";

function readBlob(blob: Blob): Promise<ArrayBuffer> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.addEventListener("load", () => {
      if (reader.result instanceof ArrayBuffer) resolve(reader.result);
      else reject(new Error("Blob did not produce an ArrayBuffer."));
    });
    reader.addEventListener("error", () => reject(reader.error ?? new Error("Blob read failed.")));
    reader.readAsArrayBuffer(blob);
  });
}

describe("browser conversion", () => {
  it("keeps faithful text unchanged and recognizes only deterministic structure", () => {
    expect(textToMarkdown("1. First\r\nC:\\work\\app", "faithful"))
      .toBe("1. First\nC:\\work\\app");

    const smart = textToMarkdown(
      "1. Deployment\n\n- First item\n- Second item\n\nKeep this line.",
      "agent-ready",
    );
    expect(smart).toContain("# Deployment");
    expect(smart).toContain("- First item\n- Second item");
    expect(smart).toContain("Keep this line.");
    expect(smart).not.toContain("# Keep this line");
  });

  it("preserves literal paragraphs and numbering inside fences and indented code", () => {
    const source = "~~~powershell\n1. Not a heading\n    C:\\work\\app\n~~~\n    2. Also code";
    expect(textToMarkdown(source, "agent-ready")).toBe(source);
  });

  it("strips Markdown semantics while preserving links, images, lists, and tables as readable text", () => {
    const output = stripMarkdown(
      "# Title\n\n- item\n\n[Guide](https://example.test)\n\n![diagram](diagram.png)\n\n| A | B |\n| --- | --- |\n| one | two |",
    );
    expect(output).toContain("Title");
    expect(output).toContain("- item");
    expect(output).toContain("Guide (https://example.test)");
    expect(output).toContain("Image: diagram");
    expect(output).toContain("A\tB");
    expect(output).toContain("one\ttwo");
  });

  it("generates a structured DOCX and imports it through the local DOCX reader", async () => {
    const generated = await handleConversion({
      id: 1,
      action: "convert",
      sourceFormat: "md",
      targetFormat: "docx",
      mode: "faithful",
      text: "# Runbook\n\n1. First\n2. Second\n\n```powershell\nGet-ChildItem C:\\work\\app\n```\n\n| Key | Value |\n| --- | --- |\n| A | B |\n",
    });

    expect(generated.ok).toBe(true);
    expect(generated.blob).toBeInstanceOf(Blob);
    const bytes = await readBlob(generated.blob!);
    expect(() => validateDocxArchive(bytes)).not.toThrow();

    const imported = await handleConversion({
      id: 2,
      action: "import",
      sourceFormat: "docx",
      targetFormat: "md",
      mode: "faithful",
      bytes,
    });
    expect(imported.error).toBeUndefined();
    expect(imported.ok).toBe(true);
    expect(imported.html).toContain("Runbook");
    expect(imported.html).toContain("Get-ChildItem C:\\work\\app");
    expect(imported.html).toContain("<table>");
    const markdown = htmlToMarkdown(imported.html!).markdown;
    expect(markdown).toMatch(/^# Runbook\n/);
    expect(markdown).toContain("```powershell\nGet-ChildItem C:\\work\\app\n```");
    expect(markdown).toContain("| Key | Value |\n| --- | --- |\n| A | B |");
    expect(markdown.indexOf("Runbook")).toBeLessThan(markdown.indexOf("First"));
    expect(imported.warnings).toEqual(expect.arrayContaining([
      expect.stringContaining("OMML equations"),
    ]));
  });

  it("keeps merged table markup and strips active and externally loaded elements", () => {
    const source = '<h1>Title</h1><img alt="Diagram" src="https://example.test/a.png" ' +
      'srcset="https://example.test/b.png 2x" style="background:url(https://example.test/c.png)">' +
      '<table><tr><td colspan="2">Merged content</td></tr></table>' +
      '<iframe src="https://example.test/frame"></iframe><a href="javascript:void(0)">Link</a>';
    const safe = sanitizeDocumentHtml(source);
    expect(safe).not.toMatch(/example\.test|javascript:|<iframe|srcset|style=/);
    const { markdown, warnings } = htmlToMarkdown(source);
    expect(markdown).toMatch(/Image: Diagram/);
    expect(markdown).toContain('<td colspan="2">Merged content</td>');
    expect(warnings).toHaveLength(2);
  });

  it("returns local diagnostics for DOC input, malformed DOCX, and unsupported equations", async () => {
    const legacy = await handleConversion({
      id: 3,
      action: "convert",
      sourceFormat: "doc",
      targetFormat: "md",
      mode: "faithful",
    });
    expect(legacy.ok).toBe(false);
    expect(legacy.error).toContain("desktop app");

    const malformed = await handleConversion({
      id: 4,
      action: "import",
      sourceFormat: "docx",
      targetFormat: "md",
      mode: "faithful",
      bytes: new TextEncoder().encode("not a DOCX archive").buffer,
    });
    expect(malformed.ok).toBe(false);
    expect(malformed.error).toContain("DOCX archive");

    const formula = await handleConversion({
      id: 5,
      action: "convert",
      sourceFormat: "md",
      targetFormat: "docx",
      mode: "faithful",
      text: "Energy $E=mc^2$",
    });
    expect(formula.ok).toBe(true);
    expect(formula.warnings.join(" ")).toContain("native OMML");
  });
});

describe("DOCX archive validation", () => {
  it("rejects path traversal and unbounded files before parser import", async () => {
    const valid = await handleConversion({
      id: 7,
      action: "convert",
      sourceFormat: "md",
      targetFormat: "docx",
      mode: "faithful",
      text: "content",
    });
    const buffer = await readBlob(valid.blob!);
    const bytes = new Uint8Array(buffer.slice(0));
    const name = new TextEncoder().encode("word/document.xml");
    let replaced = 0;
    for (let offset = 0; offset <= bytes.length - name.length; offset += 1) {
      if (name.every((value, index) => bytes[offset + index] === value)) {
        const traversal = new TextEncoder().encode(`../${"x".repeat(name.length - 3)}`);
        bytes.set(traversal, offset);
        replaced += 1;
        offset += name.length - 1;
      }
    }
    expect(replaced).toBeGreaterThanOrEqual(2);
    expect(() => validateDocxArchive(bytes.buffer)).toThrow("unsafe path");
    expect(() => validateDocxArchive(new ArrayBuffer(64 * 1024 * 1024 + 1))).toThrow(
      "ZIP directory is missing",
    );
  });
});
